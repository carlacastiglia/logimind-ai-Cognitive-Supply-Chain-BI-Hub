from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class DocumentoCategoria(str, Enum):
    contrato_sla = "Contrato SLA"
    protocolo    = "Protocolo Operativo"
    manual       = "Manual"
    regulacion   = "Regulación"
    otro         = "Otro"


# ── Ingest ───────────────────────────────────────────────────────────────────

class IngestTextRequest(BaseModel):
    titulo:         str
    categoria:      DocumentoCategoria
    contenido:      str = Field(..., min_length=50)
    fuente_archivo: Optional[str] = None
    metadata_extra: dict = Field(default_factory=dict)


class IngestResponse(BaseModel):
    titulo:            str
    chunks_procesados: int
    modelo_embedding:  str
    mensaje:           str


# ── RAG ──────────────────────────────────────────────────────────────────────

class AskOpsRequest(BaseModel):
    pregunta:         str = Field(..., min_length=10)
    categoria_filtro: Optional[DocumentoCategoria] = None
    k:                int = Field(default=4, ge=1, le=10)


class SourceDocument(BaseModel):
    titulo:    str
    categoria: str
    similitud: float
    fragmento: str


class AskOpsResponse(BaseModel):
    pregunta:     str
    respuesta:    str
    fuentes:      list[SourceDocument]
    modelo_llm:   str
    modelo_embed: str


# ── Anomalías ─────────────────────────────────────────────────────────────────

class AnomalyRequest(BaseModel):
    lookback_days:        int  = Field(default=90, ge=7, le=365)
    corredor_filtro:      Optional[str] = None
    transportista_filtro: Optional[str] = None
    actualizar_bd:        bool = Field(
        default=True,
        description="Si es True, escribe es_anomalia y score_anomalia en fact_envios",
    )


class AnomalyRecord(BaseModel):
    envio_id:        int
    orden_numero:    str
    empresa_fletera: str
    tipo_corredor:   str
    fecha_despacho:  str
    ratio_transito:  float
    ratio_costo:     float
    costo_por_kg:    float
    anomaly_score:   float


class AnomalyGroupSummary(BaseModel):
    empresa_fletera:     str
    tipo_corredor:       str
    n_anomalias:         int
    ratio_transito_prom: float
    ratio_costo_prom:    float


class AnomalyResponse(BaseModel):
    total_envios_analizados: int
    anomalias_detectadas:    int
    tasa_anomalia_pct:       float
    grupos_afectados:        list[AnomalyGroupSummary]
    top_anomalias:           list[AnomalyRecord]
    resumen_ejecutivo:       str
    modelo_ml:               str
    modelo_llm:              str
    bd_actualizada:          bool
