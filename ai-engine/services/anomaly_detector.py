"""
Detección de anomalías operativas sobre fact_envios.
Pipeline: carga SQL → feature engineering → IsolationForest
         → agrupación → resumen LLM → (opcional) write-back a BD.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from urllib.parse import urlparse

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sqlalchemy import create_engine, text

from config import get_settings
from services.db import bulk_update_anomaly_scores
from services.embeddings import embed_query
from services.llm_service import generate_anomaly_summary
from services.vector_store import search_similar

logger = logging.getLogger(__name__)

_LOAD_QUERY = text("""
    SELECT
        fe.envio_id,
        fe.orden_numero,
        fe.horas_transito_prometidas,
        fe.horas_transito_real,
        fe.costo_presupuestado,
        fe.costo_flete,
        fe.peso_kg,
        fe.estado_entrega,
        fe.fecha_despacho::text           AS fecha_despacho,
        dr.tipo_corredor,
        dr.distancia_km,
        dt.empresa_fletera,
        dt.tipo_flota
    FROM fact_envios fe
    JOIN dim_rutas          dr ON fe.ruta_id          = dr.ruta_id
    JOIN dim_transportistas dt ON fe.transportista_id = dt.transportista_id
    WHERE fe.fecha_entrega_real        IS NOT NULL
      AND fe.horas_transito_real        > 0
      AND fe.horas_transito_prometidas  > 0
      AND fe.costo_presupuestado        > 0
      AND fe.peso_kg                    > 0
      AND fe.fecha_despacho            >= :cutoff
      AND (:corredor      IS NULL OR dr.tipo_corredor    = :corredor)
      AND (:transportista IS NULL OR dt.empresa_fletera ILIKE :transportista_pat)
    ORDER BY fe.fecha_despacho DESC
""")


def _get_engine():
    url = get_settings().database_url
    p = urlparse(url)
    sa_url = (
        f"postgresql+psycopg2://{p.username}:{p.password}"
        f"@{p.hostname}:{p.port or 5432}{p.path}"
    )
    return create_engine(sa_url, pool_pre_ping=True)


def _load_data(lookback_days: int, corredor_filtro, transportista_filtro) -> pd.DataFrame:
    engine = _get_engine()
    cutoff = datetime.now() - timedelta(days=lookback_days)
    params = {
        "cutoff":          cutoff,
        "corredor":        corredor_filtro,
        "transportista":   transportista_filtro,
        "transportista_pat": f"%{transportista_filtro}%" if transportista_filtro else None,
    }
    with engine.connect() as conn:
        df = pd.read_sql(_LOAD_QUERY, conn, params=params)
    logger.info("Datos cargados: %d registros (lookback=%d días).", len(df), lookback_days)
    return df


def _engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["ratio_transito"]     = df["horas_transito_real"] / df["horas_transito_prometidas"]
    df["ratio_costo"]        = df["costo_flete"] / df["costo_presupuestado"]
    df["costo_por_kg"]       = df["costo_flete"] / df["peso_kg"]
    df["velocidad_efectiva"] = df["distancia_km"] / df["horas_transito_real"].replace(0, np.nan)
    return df


_FEATURE_COLS = ["ratio_transito", "ratio_costo", "costo_por_kg", "velocidad_efectiva"]


def _run_isolation_forest(df: pd.DataFrame, contamination: float) -> pd.DataFrame:
    df_feats = df[_FEATURE_COLS].dropna()

    if len(df_feats) < 15:
        raise ValueError(
            f"Registros insuficientes para Isolation Forest: {len(df_feats)} "
            "(mínimo 15). Amplíe el rango de fechas."
        )

    scaler   = StandardScaler()
    X_scaled = scaler.fit_transform(df_feats)

    model = IsolationForest(
        contamination=contamination,
        n_estimators=200,
        max_samples="auto",
        random_state=42,
        n_jobs=-1,
    )
    labels = model.fit_predict(X_scaled)
    scores = -model.score_samples(X_scaled)

    df = df.copy()
    df.loc[df_feats.index, "anomaly_label"] = labels
    df.loc[df_feats.index, "anomaly_score"] = scores

    logger.info(
        "IsolationForest: %d/%d marcados como anomalías (contamination=%.2f).",
        (labels == -1).sum(), len(labels), contamination,
    )
    return df


def _build_anomaly_string(anomalies: pd.DataFrame, groups: pd.DataFrame) -> str:
    lines = ["=== GRUPOS CON MAYOR INCIDENCIA ==="]
    for _, row in groups.head(5).iterrows():
        lines.append(
            f"• {row['empresa_fletera']} | {row['tipo_corredor']}: "
            f"{int(row['n_anomalias'])} anomalías, "
            f"ratio_tránsito_prom={row['ratio_transito_prom']:.2f}×, "
            f"ratio_costo_prom={row['ratio_costo_prom']:.2f}×"
        )
    lines.append("\n=== TOP 10 ENVÍOS MÁS ANÓMALOS ===")
    for _, row in anomalies.head(10).iterrows():
        lines.append(
            f"• Orden {row['orden_numero']} | {row['empresa_fletera']} | "
            f"{row['tipo_corredor']} | {str(row['fecha_despacho'])[:10]} | "
            f"ratio_tránsito={row['ratio_transito']:.2f}× | "
            f"ratio_costo={row['ratio_costo']:.2f}× | "
            f"score={row['anomaly_score']:.3f}"
        )
    return "\n".join(lines)


def _fetch_doc_context(top_transportista: str, top_corredor: str) -> str:
    query = (
        f"penalidad SLA demora {top_transportista} corredor {top_corredor} "
        f"protocolo contingencia acción correctiva"
    )
    try:
        emb  = embed_query(query)
        docs = search_similar(emb, k=3)
        if not docs:
            return ""
        return "\n\n---\n\n".join(
            f"[{d['titulo']} | {d['categoria']}]\n{d['contenido_chunk']}"
            for d in docs
        )
    except Exception as exc:
        logger.warning("No se pudo obtener contexto documental: %s", exc)
        return ""


def run_anomaly_pipeline(
    lookback_days:        int,
    corredor_filtro:      str | None,
    transportista_filtro: str | None,
    contamination:        float,
    actualizar_bd:        bool,
) -> dict:
    cfg = get_settings()

    df    = _load_data(lookback_days, corredor_filtro, transportista_filtro)
    df    = _engineer_features(df)
    total = len(df)

    df = _run_isolation_forest(df, contamination)

    anomalies_df = (
        df[df["anomaly_label"] == -1]
        .sort_values("anomaly_score", ascending=False)
        .copy()
    )
    n_anom = len(anomalies_df)

    groups = (
        anomalies_df
        .groupby(["empresa_fletera", "tipo_corredor"], as_index=False)
        .agg(
            n_anomalias         =("envio_id",       "count"),
            ratio_transito_prom =("ratio_transito",  "mean"),
            ratio_costo_prom    =("ratio_costo",     "mean"),
        )
        .round(3)
        .sort_values("n_anomalias", ascending=False)
    )

    doc_context = ""
    if not groups.empty:
        top = groups.iloc[0]
        doc_context = _fetch_doc_context(top["empresa_fletera"], top["tipo_corredor"])

    anomaly_str = _build_anomaly_string(anomalies_df, groups)
    resumen     = generate_anomaly_summary(anomaly_str, doc_context)

    bd_actualizada = False
    if actualizar_bd and not df.empty and "anomaly_label" in df.columns:
        updates = [
            (
                bool(row["anomaly_label"] == -1),
                float(row["anomaly_score"]),
                int(row["envio_id"]),
            )
            for _, row in df.dropna(subset=["anomaly_label"]).iterrows()
        ]
        bulk_update_anomaly_scores(updates)
        bd_actualizada = True

    return {
        "total_envios_analizados": total,
        "anomalias_detectadas":    n_anom,
        "tasa_anomalia_pct":       round(n_anom / total * 100, 2) if total else 0.0,
        "grupos_afectados": [
            {
                "empresa_fletera":     r["empresa_fletera"],
                "tipo_corredor":       r["tipo_corredor"],
                "n_anomalias":         int(r["n_anomalias"]),
                "ratio_transito_prom": round(float(r["ratio_transito_prom"]), 3),
                "ratio_costo_prom":    round(float(r["ratio_costo_prom"]), 3),
            }
            for _, r in groups.iterrows()
        ],
        "top_anomalias": [
            {
                "envio_id":        int(r["envio_id"]),
                "orden_numero":    r["orden_numero"],
                "empresa_fletera": r["empresa_fletera"],
                "tipo_corredor":   r["tipo_corredor"],
                "fecha_despacho":  str(r["fecha_despacho"])[:19],
                "ratio_transito":  round(float(r["ratio_transito"]),  3),
                "ratio_costo":     round(float(r["ratio_costo"]),     3),
                "costo_por_kg":    round(float(r["costo_por_kg"]),    2),
                "anomaly_score":   round(float(r["anomaly_score"]),   4),
            }
            for _, r in anomalies_df.head(20).iterrows()
        ],
        "resumen_ejecutivo": resumen,
        "modelo_ml":         "IsolationForest (scikit-learn)",
        "modelo_llm":        cfg.llm_model,
        "bd_actualizada":    bd_actualizada,
    }
