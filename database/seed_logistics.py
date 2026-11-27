#!/usr/bin/env python3
"""
seed_logistics.py
=================
Genera 8.000 envíos sintéticos para TransAndes Logistics e inyecta
anomalías intencionales detectables por Isolation Forest:

  ANOMALÍA A — Tiempo de tránsito:
    Transportes del Sur en rutas Interurbanas (últimas 2 semanas):
    tiempo_real = 2.1× a 2.8× el tiempo prometido.

  ANOMALÍA B — Costo:
    Norte Cargo S.A. en todas sus rutas (últimos 30 días):
    costo_flete = 1.65× a 2.10× el costo presupuestado.
"""

import os
import random
import sys
from datetime import date, datetime, timedelta

import numpy as np
import psycopg2
import psycopg2.extras
from dotenv import load_dotenv

load_dotenv()

random.seed(42)
np.random.seed(42)

# ─────────────────────────────────────────────────────────────
# CONSTANTES DE DOMINIO
# ─────────────────────────────────────────────────────────────

DIAS_ES = {
    0: "Lunes", 1: "Martes", 2: "Miércoles", 3: "Jueves",
    4: "Viernes", 5: "Sábado", 6: "Domingo",
}

MESES_ES = {
    1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
    5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
    9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre",
}

CL_FERIADOS: set[date] = {
    date(2024, 1, 1), date(2024, 4, 29), date(2024, 5, 1),
    date(2024, 5, 21), date(2024, 6, 20), date(2024, 6, 29),
    date(2024, 7, 16), date(2024, 8, 15), date(2024, 9, 18),
    date(2024, 9, 19), date(2024, 10, 12), date(2024, 10, 31),
    date(2024, 11, 1), date(2024, 12, 8), date(2024, 12, 25),
    date(2025, 1, 1), date(2025, 4, 18), date(2025, 5, 1),
    date(2025, 5, 21), date(2025, 6, 7), date(2025, 6, 29),
    date(2025, 7, 16), date(2025, 8, 15), date(2025, 9, 18),
    date(2025, 9, 19), date(2025, 10, 12), date(2025, 10, 31),
    date(2025, 11, 1), date(2025, 12, 8), date(2025, 12, 25),
}

# (origen, destino, distancia_km, tipo_corredor, tiempo_estimado_horas, codigo)
RUTAS_DATA = [
    ("Santiago",    "Maipú",         15,   "Urbano",       0.75,  "SCL-MIP"),
    ("Santiago",    "San Bernardo",  25,   "Urbano",       1.00,  "SCL-SBR"),
    ("Valparaíso",  "Viña del Mar",   8,   "Urbano",       0.50,  "VAL-VDM"),
    ("Concepción",  "Talcahuano",    12,   "Urbano",       0.75,  "CCP-TAL"),
    ("Santiago",    "Valparaíso",   115,   "Interurbano",  2.50,  "SCL-VAL"),
    ("Santiago",    "Concepción",   500,   "Interurbano",  7.00,  "SCL-CCP"),
    ("Santiago",    "Temuco",       680,   "Interurbano", 10.00,  "SCL-TMC"),
    ("Santiago",    "Puerto Montt", 1016,  "Interurbano", 14.00,  "SCL-PMC"),
    ("Santiago",    "Antofagasta",  1350,  "Interurbano", 18.00,  "SCL-ANF"),
    ("Santiago",    "Calama",       1670,  "Interurbano", 22.00,  "SCL-CLM"),
    ("Concepción",  "Temuco",        180,  "Interurbano",  2.75,  "CCP-TMC"),
    ("Concepción",  "Santiago",      500,  "Interurbano",  7.00,  "CCP-SCL"),
    ("Antofagasta", "Calama",        220,  "Interurbano",  3.00,  "ANF-CLM"),
    ("Santiago",    "Los Andes",     90,   "Alta Montaña", 2.25,  "SCL-LAN"),
    ("Los Andes",   "Mendoza",       160,  "Alta Montaña", 5.00,  "LAN-MDZ"),
    ("Santiago",    "Mendoza",       380,  "Frontera",    10.00,  "SCL-MDZ"),
    ("Antofagasta", "Salta",         900,  "Frontera",    18.00,  "ANF-SAL"),
]

# (empresa, rut, tipo_flota, tarifa_base, sla_horas, contacto)
TRANSPORTISTAS_DATA = [
    ("Transportes del Sur",  "76.111.222-3", "Camión Pesado",  85_000, 72,  "ops@transsur.cl"),
    ("LogiRápido Express",   "76.222.333-4", "Furgón",         25_000, 24,  "ops@lograpido.cl"),
    ("Norte Cargo S.A.",     "76.333.444-5", "Camión Liviano", 45_000, 48,  "ops@nortecargo.cl"),
    ("Andes Freight Ltd.",   "76.444.555-6", "Camión Pesado",  95_000, 96,  "ops@andesfreight.cl"),
    ("PolarFresh Chile",     "76.555.666-7", "Refrigerado",   120_000, 36,  "ops@polarfresh.cl"),
    ("MotoExpress",          "76.666.777-8", "Motocicleta",     8_000, 12,  "ops@motoexpress.cl"),
    ("Pacífico Logística",   "76.777.888-9", "Camión Liviano", 50_000, 48,  "ops@pacifico.cl"),
    ("TransMontaña S.A.",    "76.888.999-0", "Camión Pesado", 110_000, 120, "ops@transmontana.cl"),
]

# (nombre, codigo, region, ciudad, capacidad_palets, lat, lon)
CENTROS_DATA = [
    ("CD Santiago Norte", "CD-SCL-N", "Metropolitana",  "Santiago",    2000, -33.3667, -70.6333),
    ("CD Santiago Sur",   "CD-SCL-S", "Metropolitana",  "Santiago",    1500, -33.5500, -70.6667),
    ("CD Valparaíso",     "CD-VAL",   "Valparaíso",     "Valparaíso",   800, -33.0458, -71.6197),
    ("CD Concepción",     "CD-CCP",   "Biobío",         "Concepción",  1200, -36.8201, -73.0444),
    ("CD Temuco",         "CD-TMC",   "La Araucanía",   "Temuco",       600, -38.7359, -72.5904),
    ("CD Antofagasta",    "CD-ANF",   "Antofagasta",    "Antofagasta",  400, -23.6509, -70.3975),
    ("CD Puerto Montt",   "CD-PMC",   "Los Lagos",      "Puerto Montt", 500, -41.4693, -72.9424),
    ("CD Mendoza",        "CD-MDZ",   "Cuyo (AR)",      "Mendoza",      300, -32.8908, -68.8272),
]

CORREDOR_FLOTA_COMPATIBLE: dict[str, list[str]] = {
    "Urbano":       ["Motocicleta", "Furgón", "Camión Liviano"],
    "Interurbano":  ["Furgón", "Camión Liviano", "Camión Pesado", "Refrigerado"],
    "Alta Montaña": ["Camión Pesado", "Refrigerado"],
    "Frontera":     ["Camión Liviano", "Camión Pesado", "Refrigerado"],
}

PESO_RANGE: dict[str, tuple[float, float]] = {
    "Motocicleta":    (0.1,    25.0),
    "Furgón":         (1.0,   500.0),
    "Camión Liviano": (100.0, 3_000.0),
    "Camión Pesado":  (500.0, 20_000.0),
    "Refrigerado":    (50.0,  5_000.0),
}

COSTO_POR_KM: dict[str, float] = {
    "Motocicleta":    0.5,
    "Furgón":         2.0,
    "Camión Liviano": 3.5,
    "Camión Pesado":  6.0,
    "Refrigerado":    8.5,
}

CARGA_POR_FLOTA: dict[str, list[str]] = {
    "Motocicleta":    ["General", "Valor Declarado"],
    "Furgón":         ["General", "General", "Frágil", "Valor Declarado"],
    "Camión Liviano": ["General", "General", "Frágil", "Peligrosa", "Refrigerada"],
    "Camión Pesado":  ["General", "General", "General", "Peligrosa", "Frágil"],
    "Refrigerado":    ["Refrigerada", "Refrigerada", "Refrigerada", "General"],
}

MOTIVOS_RETRASO = [
    "Tráfico urbano congestionado",
    "Falla mecánica del vehículo",
    "Condiciones climáticas adversas",
    "Demora en despacho aduanero",
    "Error en dirección de entrega",
    "Cierre de ruta por accidente",
    "Desbordamiento en centro de distribución destino",
    "Huelga de trabajadores portuarios",
    "Restricción vehicular por normativa",
    "Corte de ruta por manifestación",
    "Documentación de carga incompleta",
]

MOTIVOS_SINIESTRO = [
    "Daño total por accidente vial",
    "Robo de carga en ruta",
    "Pérdida total por incendio del vehículo",
    "Daño severo por inundación",
]

MOTIVOS_DEVOLUCION = [
    "Destinatario ausente — 3 intentos fallidos",
    "Dirección de entrega incorrecta",
    "Rechazo de mercancía por destinatario",
    "Paquete dañado — rechazado en destino",
]


# ─────────────────────────────────────────────────────────────
# CONEXIÓN
# ─────────────────────────────────────────────────────────────

def get_connection() -> psycopg2.extensions.connection:
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", 5434)),
        user=os.getenv("POSTGRES_USER", "logimind"),
        password=os.getenv("POSTGRES_PASSWORD", "logimind_secret"),
        dbname=os.getenv("POSTGRES_DB", "logimind_db"),
    )


# ─────────────────────────────────────────────────────────────
# SEED: DIM_TIEMPO
# ─────────────────────────────────────────────────────────────

def seed_dim_tiempo(cursor) -> dict[date, int]:
    print("  → dim_tiempo...")
    rows = []
    d    = date(2024, 1, 1)
    end  = date(2025, 12, 31)
    while d <= end:
        iso = d.isocalendar()
        rows.append((
            d,
            d.year,
            (d.month - 1) // 3 + 1,
            d.month,
            MESES_ES[d.month],
            iso.week,
            d.weekday() + 1,
            DIAS_ES[d.weekday()],
            d.weekday() >= 5,
            d in CL_FERIADOS,
        ))
        d += timedelta(days=1)

    psycopg2.extras.execute_values(cursor, """
        INSERT INTO dim_tiempo
            (fecha, año, trimestre, mes, nombre_mes, semana_año,
             dia_semana, nombre_dia, es_fin_de_semana, es_feriado)
        VALUES %s
        ON CONFLICT (fecha) DO NOTHING
    """, rows, page_size=400)

    cursor.execute("SELECT fecha, tiempo_id FROM dim_tiempo")
    return {row[0]: row[1] for row in cursor.fetchall()}


# ─────────────────────────────────────────────────────────────
# SEED: DIMENSIONES ESTÁTICAS
# ─────────────────────────────────────────────────────────────

def seed_dim_rutas(cursor) -> list[dict]:
    print("  → dim_rutas...")
    rows = [(c, o, d, km, corr, h) for o, d, km, corr, h, c in RUTAS_DATA]
    psycopg2.extras.execute_values(cursor, """
        INSERT INTO dim_rutas
            (ruta_codigo, origen, destino, distancia_km, tipo_corredor, tiempo_estimado_horas)
        VALUES %s
        ON CONFLICT (ruta_codigo) DO NOTHING
    """, rows)
    cursor.execute(
        "SELECT ruta_id, ruta_codigo, tipo_corredor, distancia_km, tiempo_estimado_horas"
        " FROM dim_rutas"
    )
    cols = ["ruta_id", "ruta_codigo", "tipo_corredor", "distancia_km", "tiempo_estimado_horas"]
    return [dict(zip(cols, r)) for r in cursor.fetchall()]


def seed_dim_transportistas(cursor) -> list[dict]:
    print("  → dim_transportistas...")
    rows = [(emp, rut, flota, tarifa, sla, cont)
            for emp, rut, flota, tarifa, sla, cont in TRANSPORTISTAS_DATA]
    psycopg2.extras.execute_values(cursor, """
        INSERT INTO dim_transportistas
            (empresa_fletera, rut_empresa, tipo_flota, tarifa_base, sla_acordado_horas, contacto_operaciones)
        VALUES %s
        ON CONFLICT (rut_empresa) DO NOTHING
    """, rows)
    cursor.execute(
        "SELECT transportista_id, empresa_fletera, tipo_flota, tarifa_base, sla_acordado_horas"
        " FROM dim_transportistas"
    )
    cols = ["transportista_id", "empresa_fletera", "tipo_flota", "tarifa_base", "sla_acordado_horas"]
    return [dict(zip(cols, r)) for r in cursor.fetchall()]


def seed_dim_centros(cursor) -> list[dict]:
    print("  → dim_centros_distribucion...")
    rows = [(nom, cod, reg, ciu, cap, lat, lon)
            for nom, cod, reg, ciu, cap, lat, lon in CENTROS_DATA]
    psycopg2.extras.execute_values(cursor, """
        INSERT INTO dim_centros_distribucion
            (cd_nombre, cd_codigo, region, ciudad, capacidad_palets, latitud, longitud)
        VALUES %s
        ON CONFLICT (cd_codigo) DO NOTHING
    """, rows)
    cursor.execute("SELECT cd_id, cd_nombre, ciudad FROM dim_centros_distribucion")
    return [dict(zip(["cd_id", "cd_nombre", "ciudad"], r)) for r in cursor.fetchall()]


# ─────────────────────────────────────────────────────────────
# SEED: FACT_ENVIOS
# ─────────────────────────────────────────────────────────────

def _pick_transportista(corredor: str, transportistas: list[dict]) -> dict:
    flotas_ok    = CORREDOR_FLOTA_COMPATIBLE[corredor]
    compatibles  = [t for t in transportistas if t["tipo_flota"] in flotas_ok]
    return random.choice(compatibles if compatibles else transportistas)


def _calcular_costo(ruta: dict, transportista: dict, peso_kg: float) -> tuple[float, float]:
    cpm           = float(COSTO_POR_KM[transportista["tipo_flota"]])
    tarifa_base   = float(transportista["tarifa_base"])
    distancia_km  = float(ruta["distancia_km"])
    base          = tarifa_base * 0.25 + distancia_km * cpm * (1.0 + float(peso_kg) / 6_000.0)
    presupuestado = round(base * random.uniform(0.95, 1.05), 2)
    flete         = round(presupuestado * random.uniform(0.92, 1.10), 2)
    return presupuestado, flete


def generate_and_insert_envios(
    cursor,
    rutas:         list[dict],
    transportistas: list[dict],
    centros:       list[dict],
    tiempo_map:    dict[date, int],
    n:             int = 8_000,
) -> None:
    print(f"  → fact_envios ({n:,} registros)...")

    fecha_fin         = date.today() - timedelta(days=1)
    fecha_ini         = date(2024, 1, 1)
    anomaly_a_start   = fecha_fin - timedelta(days=14)
    anomaly_b_start   = fecha_fin - timedelta(days=30)

    delta   = (fecha_fin - fecha_ini).days + 1
    all_dates = [fecha_ini + timedelta(days=i) for i in range(delta)]
    weights   = [2.0 if d.weekday() < 5 else 0.5 for d in all_dates]
    total_w   = sum(weights)
    weights   = [w / total_w for w in weights]

    selected_dates = random.choices(all_dates, weights=weights, k=n)
    selected_dates.sort()

    INSERT_SQL = """
        INSERT INTO fact_envios (
            orden_numero, tiempo_id, ruta_id, transportista_id,
            cd_origen_id, cd_destino_id,
            fecha_despacho, fecha_entrega_prometida, fecha_entrega_real,
            horas_transito_prometidas, horas_transito_real,
            costo_flete, costo_presupuestado,
            peso_kg, volumen_m3, tipo_carga,
            estado_entrega, motivo_demora, es_anomalia
        ) VALUES %s
    """

    batch: list[tuple] = []

    def flush() -> None:
        psycopg2.extras.execute_values(cursor, INSERT_SQL, batch, page_size=500)
        batch.clear()

    for i, fecha in enumerate(selected_dates):
        ruta          = random.choice(rutas)
        corredor      = ruta["tipo_corredor"]
        transportista = _pick_transportista(corredor, transportistas)
        cd_origen     = random.choice(centros)
        cd_destino    = random.choice([c for c in centros if c["cd_id"] != cd_origen["cd_id"]])

        hora   = random.randint(7, 18) if fecha.weekday() < 5 else random.randint(8, 14)
        minuto = random.randint(0, 59)
        fecha_despacho = datetime(fecha.year, fecha.month, fecha.day, hora, minuto)

        tiempo_est_h           = float(ruta["tiempo_estimado_horas"])
        horas_prom             = round(tiempo_est_h * random.uniform(1.0, 1.12), 2)
        fecha_entrega_prometida = fecha_despacho + timedelta(hours=horas_prom)

        # ── Anomalías ───────────────────────────────────────────────────────
        es_anom_a = (
            fecha >= anomaly_a_start
            and transportista["empresa_fletera"] == "Transportes del Sur"
            and corredor == "Interurbano"
        )
        es_anom_b = (
            fecha >= anomaly_b_start
            and transportista["empresa_fletera"] == "Norte Cargo S.A."
        )

        r = random.random()
        if es_anom_a:
            estado      = "Retrasado"
            mult        = random.uniform(2.1, 2.8)
            motivo      = random.choice([
                "Falla mecánica del vehículo",
                "Desbordamiento en centro de distribución destino",
                "Incidente en ruta — vehículo fuera de servicio",
                "Problemas de documentación de carga",
            ])
            es_anomalia = True
        elif r < 0.030:
            estado      = "Siniestrado"
            mult        = random.uniform(2.5, 5.0) if random.random() > 0.4 else None
            motivo      = random.choice(MOTIVOS_SINIESTRO)
            es_anomalia = False
        elif r < 0.210:
            estado      = "Retrasado"
            mult        = random.uniform(1.08, 2.0)
            motivo      = random.choice(MOTIVOS_RETRASO)
            es_anomalia = False
        elif r < 0.240:
            estado      = "Devuelto"
            mult        = random.uniform(1.0, 1.4)
            motivo      = random.choice(MOTIVOS_DEVOLUCION)
            es_anomalia = False
        else:
            estado      = "A tiempo"
            mult        = random.uniform(0.84, 1.05)
            motivo      = None
            es_anomalia = False

        horas_real         = round(horas_prom * mult, 2) if mult is not None else None
        fecha_entrega_real = (
            fecha_despacho + timedelta(hours=horas_real) if horas_real else None
        )

        tipo_carga = random.choice(CARGA_POR_FLOTA[transportista["tipo_flota"]])
        peso_kg    = round(random.uniform(*PESO_RANGE[transportista["tipo_flota"]]), 2)
        volumen_m3 = round(peso_kg / random.uniform(280, 620), 3)

        presupuestado, flete = _calcular_costo(ruta, transportista, peso_kg)
        if es_anom_b:
            flete = round(presupuestado * random.uniform(1.65, 2.10), 2)
        elif estado == "Retrasado":
            flete = round(presupuestado * random.uniform(1.0, 1.28), 2)
        elif estado == "Siniestrado":
            flete = round(presupuestado * random.uniform(0.95, 1.6), 2)

        tiempo_id = tiempo_map.get(fecha)

        batch.append((
            f"TLA-{i + 1:08d}",
            tiempo_id,
            ruta["ruta_id"],
            transportista["transportista_id"],
            cd_origen["cd_id"],
            cd_destino["cd_id"],
            fecha_despacho,
            fecha_entrega_prometida,
            fecha_entrega_real,
            horas_prom,
            horas_real,
            flete,
            presupuestado,
            peso_kg,
            volumen_m3,
            tipo_carga,
            estado,
            motivo,
            es_anomalia,
        ))

        if len(batch) >= 500:
            flush()
            print(f"    {i + 1:,} / {n:,}", end="\r")

    if batch:
        flush()
    print(f"    {n:,} / {n:,} ✓")


# ─────────────────────────────────────────────────────────────
# ENTRYPOINT
# ─────────────────────────────────────────────────────────────

def main() -> None:
    print("╔══════════════════════════════════════════╗")
    print("║  LogiMind AI — Seed TransAndes Logistics ║")
    print("╚══════════════════════════════════════════╝")

    conn = get_connection()
    conn.autocommit = False
    cur  = conn.cursor()

    try:
        print("\n[1/5] Limpiando tablas existentes...")
        cur.execute("""
            TRUNCATE TABLE fact_envios RESTART IDENTITY CASCADE;
            TRUNCATE TABLE dim_centros_distribucion, dim_transportistas,
                           dim_rutas, dim_tiempo
            RESTART IDENTITY CASCADE;
        """)
        conn.commit()

        print("\n[2/5] Insertando dimensiones...")
        tiempo_map     = seed_dim_tiempo(cur);       conn.commit()
        rutas          = seed_dim_rutas(cur);        conn.commit()
        transportistas = seed_dim_transportistas(cur); conn.commit()
        centros        = seed_dim_centros(cur);      conn.commit()

        print("\n[3/5] Generando fact_envios...")
        generate_and_insert_envios(cur, rutas, transportistas, centros, tiempo_map, n=8_000)
        conn.commit()

        print("\n[4/5] Resumen de anomalías inyectadas:")
        cur.execute("""
            SELECT dt.empresa_fletera, dr.tipo_corredor,
                   COUNT(*) AS total,
                   ROUND(AVG(fe.horas_transito_real
                             / NULLIF(fe.horas_transito_prometidas, 0)), 2) AS ratio_prom
            FROM fact_envios fe
            JOIN dim_transportistas dt ON fe.transportista_id = dt.transportista_id
            JOIN dim_rutas          dr ON fe.ruta_id          = dr.ruta_id
            WHERE fe.es_anomalia = TRUE
            GROUP BY dt.empresa_fletera, dr.tipo_corredor
        """)
        for row in cur.fetchall():
            print(f"    ✗ {row[0]} | {row[1]} | {row[2]} envíos | ratio tránsito: {row[3]}×")

        cur.execute("SELECT COUNT(*) FROM fact_envios")
        total = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM fact_envios WHERE es_anomalia = TRUE")
        anom  = cur.fetchone()[0]

        print(f"\n✅ Seed completo: {total:,} envíos | {anom} anomalías (Tipo A) inyectadas")
        print("   Base de datos lista para Power BI y detección de anomalías ML.")

    except Exception as exc:
        conn.rollback()
        print(f"\n❌ Error durante el seed: {exc}", file=sys.stderr)
        raise
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()