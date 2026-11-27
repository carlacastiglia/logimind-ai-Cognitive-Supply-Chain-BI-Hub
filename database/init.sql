-- ============================================================
-- LogiMind AI — Schema PostgreSQL + pgvector
-- TransAndes Logistics: Star Schema + Vector Store
-- ============================================================

CREATE EXTENSION IF NOT EXISTS vector;

-- ─────────────────────────────────────────────────────────────
-- DIMENSIONES
-- ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS dim_tiempo (
    tiempo_id        SERIAL      PRIMARY KEY,
    fecha            DATE        NOT NULL UNIQUE,
    año              SMALLINT    NOT NULL,
    trimestre        SMALLINT    NOT NULL,
    mes              SMALLINT    NOT NULL,
    nombre_mes       VARCHAR(20) NOT NULL,
    semana_año       SMALLINT    NOT NULL,
    dia_semana       SMALLINT    NOT NULL,
    nombre_dia       VARCHAR(20) NOT NULL,
    es_fin_de_semana BOOLEAN     NOT NULL,
    es_feriado       BOOLEAN     NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS dim_rutas (
    ruta_id               SERIAL       PRIMARY KEY,
    ruta_codigo           VARCHAR(20)  NOT NULL UNIQUE,
    origen                VARCHAR(100) NOT NULL,
    destino               VARCHAR(100) NOT NULL,
    distancia_km          NUMERIC(8,2) NOT NULL,
    tipo_corredor         VARCHAR(30)  NOT NULL
                              CHECK (tipo_corredor IN ('Urbano','Interurbano','Alta Montaña','Frontera')),
    tiempo_estimado_horas NUMERIC(6,2) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_transportistas (
    transportista_id     SERIAL        PRIMARY KEY,
    empresa_fletera      VARCHAR(100)  NOT NULL,
    rut_empresa          VARCHAR(20)   NOT NULL UNIQUE,
    tipo_flota           VARCHAR(30)   NOT NULL
                             CHECK (tipo_flota IN ('Motocicleta','Furgón','Camión Liviano','Camión Pesado','Refrigerado')),
    tarifa_base          NUMERIC(10,2) NOT NULL,
    sla_acordado_horas   SMALLINT      NOT NULL,
    contacto_operaciones VARCHAR(120),
    activo               BOOLEAN       NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS dim_centros_distribucion (
    cd_id            SERIAL       PRIMARY KEY,
    cd_codigo        VARCHAR(20)  NOT NULL UNIQUE,
    cd_nombre        VARCHAR(100) NOT NULL,
    region           VARCHAR(100) NOT NULL,
    ciudad           VARCHAR(100) NOT NULL,
    capacidad_palets INTEGER      NOT NULL,
    latitud          NUMERIC(10,7),
    longitud         NUMERIC(10,7),
    activo           BOOLEAN      NOT NULL DEFAULT TRUE
);

-- ─────────────────────────────────────────────────────────────
-- TABLA DE HECHOS
-- ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS fact_envios (
    envio_id                  SERIAL        PRIMARY KEY,
    orden_numero              VARCHAR(30)   NOT NULL UNIQUE,
    tiempo_id                 INTEGER       REFERENCES dim_tiempo(tiempo_id),
    ruta_id                   INTEGER       REFERENCES dim_rutas(ruta_id),
    transportista_id          INTEGER       REFERENCES dim_transportistas(transportista_id),
    cd_origen_id              INTEGER       REFERENCES dim_centros_distribucion(cd_id),
    cd_destino_id             INTEGER       REFERENCES dim_centros_distribucion(cd_id),
    fecha_despacho            TIMESTAMP     NOT NULL,
    fecha_entrega_prometida   TIMESTAMP     NOT NULL,
    fecha_entrega_real        TIMESTAMP,
    horas_transito_prometidas NUMERIC(7,2)  NOT NULL,
    horas_transito_real       NUMERIC(7,2),
    costo_flete               NUMERIC(12,2) NOT NULL,
    costo_presupuestado       NUMERIC(12,2) NOT NULL,
    peso_kg                   NUMERIC(10,2) NOT NULL,
    volumen_m3                NUMERIC(8,3),
    tipo_carga                VARCHAR(30)
                                  CHECK (tipo_carga IN ('General','Frágil','Peligrosa','Refrigerada','Valor Declarado')),
    estado_entrega            VARCHAR(30)
                                  CHECK (estado_entrega IN ('A tiempo','Retrasado','Siniestrado','Devuelto')),
    motivo_demora             VARCHAR(150),
    es_anomalia               BOOLEAN       NOT NULL DEFAULT FALSE,
    score_anomalia            NUMERIC(6,4),
    created_at                TIMESTAMP     NOT NULL DEFAULT NOW()
);

-- ─────────────────────────────────────────────────────────────
-- TABLA VECTORIAL — Base documental RAG
-- ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS documentos_logisticos (
    doc_id          SERIAL        PRIMARY KEY,
    titulo          VARCHAR(200)  NOT NULL,
    categoria       VARCHAR(50)   NOT NULL
                        CHECK (categoria IN ('Contrato SLA','Protocolo Operativo','Manual','Regulación','Otro')),
    contenido_chunk TEXT          NOT NULL,
    chunk_index     SMALLINT      NOT NULL,
    fuente_archivo  VARCHAR(300),
    embedding       vector(768),
    metadata        JSONB         NOT NULL DEFAULT '{}'::jsonb,
    created_at      TIMESTAMP     NOT NULL DEFAULT NOW()
);

-- ─────────────────────────────────────────────────────────────
-- ÍNDICES
-- ─────────────────────────────────────────────────────────────

CREATE INDEX IF NOT EXISTS idx_fe_tiempo        ON fact_envios(tiempo_id);
CREATE INDEX IF NOT EXISTS idx_fe_transportista  ON fact_envios(transportista_id);
CREATE INDEX IF NOT EXISTS idx_fe_ruta           ON fact_envios(ruta_id);
CREATE INDEX IF NOT EXISTS idx_fe_estado         ON fact_envios(estado_entrega);
CREATE INDEX IF NOT EXISTS idx_fe_fecha_despacho ON fact_envios(fecha_despacho);
CREATE INDEX IF NOT EXISTS idx_fe_anomalia       ON fact_envios(es_anomalia) WHERE es_anomalia = TRUE;

CREATE INDEX IF NOT EXISTS idx_docs_embedding
    ON documentos_logisticos
    USING hnsw (embedding vector_cosine_ops)
    WITH (m = 16, ef_construction = 64);

CREATE INDEX IF NOT EXISTS idx_docs_categoria ON documentos_logisticos(categoria);
CREATE INDEX IF NOT EXISTS idx_docs_metadata  ON documentos_logisticos USING gin(metadata);
