<div align="center">

# 🧠 LogiMind AI
## Cognitive Supply Chain & BI Hub

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16_+_pgvector-4169E1?style=flat-square&logo=postgresql&logoColor=white)](https://postgresql.org)
[![LangChain](https://img.shields.io/badge/LangChain-0.2-1C3C3C?style=flat-square)](https://langchain.com)
[![Ollama](https://img.shields.io/badge/Ollama-LLM_Local-black?style=flat-square)](https://ollama.ai)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.5-F7931E?style=flat-square&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)](https://docker.com)
[![Power BI](https://img.shields.io/badge/Power_BI-Dashboard-F2C811?style=flat-square&logo=powerbi&logoColor=black)](https://powerbi.microsoft.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-22C55E?style=flat-square)](LICENSE)

**Integración profesional entre Business Intelligence (Power BI) e Inteligencia Artificial  
(RAG, Machine Learning y LLMs locales) aplicada a la gestión de Logística y Cadena de Suministro.**

[🚀 Inicio Rápido](#-despliegue-en-3-pasos) · [🏛️ Arquitectura](#️-arquitectura) · [🔌 API](#-api--endpoints-y-ejemplos) · [📊 Power BI](#-power-bi) · [🛡️ Gobernanza IA](#️-gobernanza-de-ia)

</div>

---

## Capturas del Tablero

### 1. Resumen Ejecutivo & SLA
Vista general con KPIs semaforizados, evolución mensual (Volumen vs. OTIF %), ranking de transportistas por desvío presupuestario y narrativa operativa de LogiMind AI.

![Resumen Ejecutivo & SLA](powerbi/images/resumen_ejecutivo_sla.png)

### 2. Corredores y Centros de Distribución
Matriz de desempeño por corredor, cuellos de botella por Centro de Distribución y comparativa de Costo por Kg (CLP) vs. cumplimiento OTIF %.

![Corredores y CDs](powerbi/images/corredores_y_centros_de_distribucion.png)

### 3. Auditoría de Anomalías y Costos (>1.65x)
Dispersión de costos presupuestados vs. reales, árbol de descomposición de sobrecostos y tabla detallada de envíos críticos con fecha de despacho, motivo de demora y score de anomalía promedio.

![Auditoría de Anomalías](powerbi/images/auditoria_de_anomalias.png)

<details>
<summary>Ver ejemplos de filtrado interactivo (2025)</summary>

#### Filtro: 2025 | Andes Freight Ltd. | Alta Montaña
![Resumen Ejecutivo Filtrado](powerbi/images/resumen_ejecutivo_sla_2025_altamontania.png)

#### Filtro: 2025 | LogiRápido Express | Interurbano
![Corredores y CDs Filtrado](powerbi/images/corredores_y_centros_de_distribucion_2025_interurbano.png)

</details>

## 🎯 Propuesta de Valor

# LogiMind AI — Cognitive Supply Chain Platform

Microservicio y plataforma analítica de IA aplicada a operaciones logísticas (**TransAndes Logistics**), diseñada para unificar **Business Intelligence**, **Retrieval-Augmented Generation (RAG) 100 % local** y **Machine Learning clásico**.

**LogiMind AI** Sistema de inteligencia operativa de un operador regional de distribución y última milla, integrando tres capas que típicamente operan en silos:

| Capa | Tecnología Central | Capacidad Demostrada |
|------|--------------------|----------------------|
| **BI Estructurado** | Power BI + PostgreSQL (Star Schema) | KPIs operativos, análisis MoM y drill-down por corredor y transportista |
| **RAG Documental** | LangChain + pgvector + Ollama | Respuestas contextuales sobre contratos SLA, políticas de costos, protocolos y manuales operativos |
| **ML Operativo** | Scikit-Learn (`IsolationForest`) + LLM local | Detección automática de anomalías en tiempos de tránsito y costos con resumen ejecutivo IA |

> **Principio arquitectónico central:** todos los modelos de IA corren **100 % localmente** mediante Ollama (`nomic-embed-text` para embeddings, `llama3.2:1b` para generación). Los contratos comerciales, SLAs y datos operativos sensibles **nunca abandonan la infraestructura propia**.

---

## Capacidades principales
- **Detección de Anomalías Operativas (ML):** Modelo `IsolationForest` (scikit-learn) entrenado sobre indicadores de tránsito (`ratio_transito`) y desvíos de flete (`ratio_costo`, `costo_por_kg`) en corredores *Urbano*, *Interurbano*, *Alta Montaña* y *Frontera*, complementado con resúmenes ejecutivos generados por LLM local (`llama3.2:1b`).
- **Asistente Operativo RAG:** Ingesta de documentos PDF/Markdown (`nomic-embed-text`), almacenamiento vectorial en PostgreSQL (`pgvector`) y consulta contextual sobre contratos SLA, regulaciones de costos, protocolos y manuales operativos.
- **Modelo Dimensional listo para BI:** Esquema estrella en PostgreSQL (`fact_envios`, `dim_tiempo`, `dim_rutas`, `dim_transportistas`, `dim_centros_distribucion`) poblado con 8.000 envíos sintéticos y anomalías controladas para consumo directo desde Power BI.


## 🛠️ Stack Tecnológico

| Categoría | Tecnología | Versión | Rol |
|-----------|-----------|---------|-----|
| **LLM local** | Ollama + llama3.2:1b | latest | Generación de texto: resúmenes y respuestas RAG |
| **Embeddings** | nomic-embed-text | v1 | Vectorización de documentos y queries (768 dims) |
| **Vector DB** | PostgreSQL + pgvector | 16 + 0.7 | Embeddings con índice HNSW + star schema operativo |
| **RAG** | LangChain | 0.2 | Orquestación de pipeline RAG (chunking, retrieval, prompting) |
| **ML** | Scikit-Learn | 1.5 | IsolationForest para detección de anomalías multivariada |
| **API** | FastAPI + Pydantic | 0.111 / 2.7 | Microservicio con tipado estricto y documentación OpenAPI |
| **BI** | Power BI Desktop | latest | Dashboards con DAX avanzado conectado a PostgreSQL |
| **Infra** | Docker Compose | v2 | Despliegue reproducible de todos los servicios |


## 🏛️ Arquitectura

```mermaid
flowchart TD
    PBI(["🗂️ Power BI Desktop"])
    USER(["👤 Operador / Analista"])

    subgraph docker["🐳  Docker Compose Network"]
        subgraph api["🐍  FastAPI  ·  ai-engine  ·  :8000"]
            INGEST["📥 POST /ingest\nIndexar PDF / Markdown"]
            ASKOPS["🤖 POST /ask-ops\nRAG sobre SLA y protocolos"]
            ANOMALY["📊 POST /analyze-anomalies\nML + resumen ejecutivo LLM"]
        end
        subgraph pg["🐘  PostgreSQL + pgvector  ·  :5432"]
            STAR[("⭐ Star Schema\nfact_envios  ·  4 dims\n8 000 envíos sintéticos")]
            VSTORE[("🔍 Vector Store\ndocumentos_logisticos\nHNSW index  ·  768d")]
        end
        subgraph ollama["🦙  Ollama  ·  :11434"]
            EMBED["nomic-embed-text\nEmbeddings 768 dims"]
            LLM["llama3.2:1b\n100 % local · sin API externa"]
        end
        IF["🔬 IsolationForest\n+ StandardScaler\nScikit-Learn"]
    end

    USER -->|"upload PDF / .md"| INGEST
    USER -->|"consulta en lenguaje natural"| ASKOPS
    USER -->|"trigger análisis KPI"| ANOMALY
    PBI -->|"ODBC / native connector"| STAR

    INGEST -->|"chunk + embed"| EMBED
    EMBED -->|"vector 768d"| VSTORE
    ASKOPS -->|"embed query"| EMBED
    ASKOPS -->|"cosine search  k=4"| VSTORE
    ASKOPS -->|"contexto + pregunta"| LLM
    ANOMALY -->|"SQL + feature eng."| STAR
    STAR -->|"DataFrame"| IF
    IF -->|"anomaly scores"| ANOMALY
    ANOMALY -->|"embed context query"| EMBED
    ANOMALY -->|"retrieve SLA / protocols"| VSTORE
    ANOMALY -->|"anomaly data + context"| LLM
    ANOMALY -->|"write-back  es_anomalia"| STAR
```

---

## 🚀 Despliegue en 3 Pasos

**Prerrequisitos:** Docker Desktop, 6 GB RAM disponibles, Python 3.11+

### Paso 1 — Clonar y configurar

```bash
git clone https://github.com/carlacastiglia/logimind-ai.git
cd logimind-ai
cp .env.example .env
```

### Paso 2 — Levantar servicios, descargar modelos y poblar la BD

```bash
make setup
# Ejecuta: docker compose up -d → pull modelos Ollama → seed 8.000 envíos
# Tiempo estimado: 5–15 min (primera vez)
```

### Paso 3 — Indexar los documentos operativos e iniciar el RAG

```bash
curl -X POST http://localhost:8000/api/v1/ingest/file \
  -F "titulo=Contrato SLA Transportes del Sur" \
  -F "categoria=Contrato SLA" \
  -F "file=@docs_operativos/contrato_sla_transportes_del_sur.md"

curl -X POST http://localhost:8000/api/v1/ingest/file \
  -F "titulo=Protocolo de Contingencia en Rutas" \
  -F "categoria=Protocolo Operativo" \
  -F "file=@docs_operativos/protocolo_contingencia_rutas.md"

curl -X POST http://localhost:8000/api/v1/ingest/file \
  -F "titulo=Manual de Gestión de Reclamos" \
  -F "categoria=Manual" \
  -F "file=@docs_operativos/manual_gestion_reclamos.md"
```

✅ **API + Swagger UI** → http://localhost:8000/docs  
✅ **Health check** → http://localhost:8000/health  
✅ **PostgreSQL** → localhost:5432 (usuario: `logimind`)

---

## 🔬 Anomalías Inyectadas

El script `seed_logistics.py` inyecta dos anomalías intencionales detectables por Isolation Forest:

| ID | Transportista | Corredor | Ventana | Patrón |
|----|--------------|----------|---------|--------|
| **A** | Transportes del Sur | Interurbano | Últimas 2 semanas | `ratio_transito` = 2.1–2.8× |
| **B** | Norte Cargo S.A. | Todos | Últimos 30 días | `ratio_costo` = 1.65–2.1× |

```bash
# Validar detección tras ejecutar /analyze-anomalies
docker compose exec postgres psql -U logimind -d logimind_db -c "
  SELECT dt.empresa_fletera, dr.tipo_corredor, COUNT(*) AS anomalias_ia
  FROM fact_envios fe
  JOIN dim_transportistas dt ON fe.transportista_id = dt.transportista_id
  JOIN dim_rutas dr ON fe.ruta_id = dr.ruta_id
  WHERE fe.es_anomalia = TRUE
  GROUP BY dt.empresa_fletera, dr.tipo_corredor
  ORDER BY anomalias_ia DESC;"
```

---

## 🔌 API — Endpoints y Ejemplos

### POST /api/v1/ask-ops — RAG logístico

```bash
curl -X POST http://localhost:8000/api/v1/ask-ops \
  -H "Content-Type: application/json" \
  -d '{
    "pregunta": "¿Qué penalidad aplica si Transportes del Sur supera las 48hs en corredor interurbano?",
    "k": 4
  }'
```

### POST /api/v1/analyze-anomalies — Detección ML + LLM

```bash
curl -X POST http://localhost:8000/api/v1/analyze-anomalies \
  -H "Content-Type: application/json" \
  -d '{"lookback_days": 90, "actualizar_bd": true}'
```

> ⏱️ Tiempos esperados (CPU, llama3.2:1b): `/ingest` ~8–15s · `/ask-ops` ~15–35s · `/analyze-anomalies` ~40–90s

---

## 📊 Power BI

**Conexión:** Obtener datos → PostgreSQL → `localhost:5432` / `logimind_db` → Importar `fact_envios`, `dim_*`, `vw_kpis_*`

**KPIs DAX implementados:**

| # | Medida | Semáforo |
|---|--------|---------|
| 1 | OTIF % | 🟢 >92% · 🟡 85–92% · 🔴 <85% |
| 2 | Lead Time Real vs. Prometido | 🟢 >100% eficiencia |
| 3 | Costo por Kg (CLP) | Línea base mensual |
| 4 | Desvío Presupuestario % | 🟢 <5% · 🔴 >10% |
| 5 | Variación MoM Lead Time | 🟢 <0% · 🔴 >10% |
| 6 | Flag Anomalía IA % | 🟢 <2% · 🔴 >5% |

Ver código DAX completo en [`powerbi/README_powerbi.md`](powerbi/README_powerbi.md).

---

## 🛡️ Gobernanza de IA

### 1. Privacidad con LLMs Locales

Todos los modelos corren en Ollama local dentro de la red Docker. Ningún dato sensible (contratos, costos, rutas) es enviado a APIs externas. Compatible con ISO 27001, GDPR y contratos NDA.

### 2. Control de Alucinaciones en Contratos SLA

- **RAG con citación obligatoria:** cada respuesta incluye los fragmentos fuente con score de similitud.
- **Temperatura baja (0.1):** mínima creatividad, máxima fidelidad al contexto documental.
- **Prompt de sistema estricto:** el LLM declara explícitamente cuando el contexto es insuficiente.
- **Human-in-the-loop:** las respuestas son herramientas de apoyo, no decisiones autónomas.

### 3. Detección de Data Drift sobre KPIs Operativos

- `IsolationForest` se re-entrena en cada llamada sobre una ventana deslizante (`lookback_days`).
- La tasa de anomalías debería mantenerse cerca del parámetro `contamination` (~5%).
- Monitoreo mensual de `ratio_transito` y `ratio_costo` por corredor vía `vw_kpis_mensual`.
- Alerta cuando tasa real supera el 10% durante 7 días consecutivos (medida DAX en Power BI).

---

## 📁 Estructura del Proyecto

```
logimind-ai/
├── .env.example / .gitignore / docker-compose.yml / Makefile
├── ai-engine/           # FastAPI: config, schemas, services, routers
├── database/            # init.sql + seed_logistics.py (8.000 envíos)
├── docs_operativos/     # 3 documentos Markdown para indexar con RAG
├── powerbi/queries/     # Vistas SQL y guía DAX
└── scripts/             # setup_models.sh, run_seed.sh
```

---

## 🗺️ Roadmap

- [ ] Autenticación API con JWT / API-key
- [ ] Dashboard Streamlit como alternativa web al Power BI
- [ ] Soporte para modelos más potentes (`llama3.1:8b`, `mistral:7b`)
- [ ] MLflow tracking para ejecuciones del IsolationForest
- [ ] GitHub Actions: lint + tests unitarios del microservicio
- [ ] Alertas automáticas de drift vía webhook / email

---

## 👤 Autor

**Carla Castiglia** — Data & AI Engineer  
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0077B5?style=flat-square&logo=linkedin)](https://www.linkedin.com/in/carla-castiglia-fullstack-developer/)
[![GitHub](https://img.shields.io/badge/GitHub-Follow-181717?style=flat-square&logo=github)](https://github.com/carlacastiglia)

---

## 📄 Licencia

Distribuido bajo licencia **MIT**. Ver [`LICENSE`](LICENSE) para más detalles.

---

<div align="center">

*Construido con 🧠 IA local · 🐘 PostgreSQL · 🐍 Python · 🗂️ Power BI*  
*TransAndes Logistics es una empresa ficticia creada con fines demostrativos*

</div>
