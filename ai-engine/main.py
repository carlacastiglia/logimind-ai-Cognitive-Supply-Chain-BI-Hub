"""
LogiMind AI — FastAPI Application Entry Point
Cognitive Supply Chain & BI Hub para TransAndes Logistics
"""
from __future__ import annotations

import logging

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import get_settings
from routers import anomalies, ingest, rag
from services.db import get_pool

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

cfg = get_settings()

app = FastAPI(
    title="LogiMind AI — Cognitive Supply Chain API",
    description=(
        "Microservicio de IA para operaciones logísticas de TransAndes Logistics.\n\n"
        "**Endpoints principales:**\n"
        "- `POST /api/v1/ingest/file` — Indexa documentos PDF/Markdown en pgvector\n"
        "- `POST /api/v1/ingest/text` — Indexa texto directo en pgvector\n"
        "- `POST /api/v1/ask-ops` — RAG logístico sobre contratos y protocolos\n"
        "- `POST /api/v1/analyze-anomalies` — Detección ML de anomalías en KPIs\n"
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(ingest.router,    prefix="/api/v1", tags=["📥 Ingesta RAG"])
app.include_router(rag.router,       prefix="/api/v1", tags=["🤖 RAG Logístico"])
app.include_router(anomalies.router, prefix="/api/v1", tags=["📊 Detección de Anomalías"])


@app.on_event("startup")
async def startup():
    logger.info("Iniciando LogiMind AI v1.0.0...")

    try:
        get_pool()
        logger.info("✅ PostgreSQL: pool de conexiones listo.")
    except Exception as exc:
        logger.error("❌ PostgreSQL no disponible en startup: %s", exc)

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp   = await client.get(f"{cfg.ollama_base_url}/api/tags")
            models = [m["name"] for m in resp.json().get("models", [])]
            logger.info("✅ Ollama disponible. Modelos: %s", models)
            if cfg.embed_model not in " ".join(models):
                logger.warning(
                    "⚠️  Modelo '%s' no encontrado. Ejecute 'make models'.",
                    cfg.embed_model,
                )
    except Exception as exc:
        logger.warning("⚠️  Ollama no disponible en startup: %s", exc)


@app.get("/health", tags=["🔧 Sistema"], summary="Estado de dependencias")
async def health():
    checks: dict[str, str] = {}

    try:
        pool = get_pool()
        conn = pool.getconn()
        pool.putconn(conn)
        checks["postgresql"] = "ok"
    except Exception as exc:
        checks["postgresql"] = f"error: {exc}"

    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get(f"{cfg.ollama_base_url}/api/tags")
        checks["ollama"] = "ok" if resp.status_code == 200 else f"http_{resp.status_code}"
    except Exception as exc:
        checks["ollama"] = f"error: {exc}"

    overall = "ok" if all(v == "ok" for v in checks.values()) else "degraded"

    return JSONResponse(
        status_code=200 if overall == "ok" else 503,
        content={
            "status":  overall,
            "service": "LogiMind AI",
            "version": "1.0.0",
            "checks":  checks,
            "config":  {
                "embed_model": cfg.embed_model,
                "llm_model":   cfg.llm_model,
            },
        },
    )


@app.get("/", include_in_schema=False)
async def root():
    return {"message": "LogiMind AI 🚀 — Documentación en /docs"}
