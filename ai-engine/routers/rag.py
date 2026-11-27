"""POST /api/v1/ask-ops — RAG logístico sobre documentos operativos."""
from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, status

from config import get_settings
from schemas.models import AskOpsRequest, AskOpsResponse, SourceDocument
from services.embeddings import embed_query
from services.llm_service import generate_rag_response
from services.vector_store import count_documents, search_similar

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/ask-ops",
    response_model=AskOpsResponse,
    summary="Consulta RAG sobre contratos SLA, protocolos y manuales operativos",
)
async def ask_ops(request: AskOpsRequest):
    if count_documents() == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(
                "No hay documentos indexados. "
                "Ejecute primero POST /api/v1/ingest/file o /ingest/text."
            ),
        )

    cfg = get_settings()

    try:
        query_emb = embed_query(request.pregunta)
    except Exception as exc:
        logger.exception("Error al generar embedding de consulta.")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Ollama no disponible para embeddings: {exc}",
        )

    docs = search_similar(
        query_embedding=query_emb,
        k=request.k,
        categoria=request.categoria_filtro.value if request.categoria_filtro else None,
    )

    if not docs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontraron fragmentos relevantes para la consulta.",
        )

    context = "\n\n---\n\n".join(
        f"[Fuente: {d['titulo']} | {d['categoria']}]\n{d['contenido_chunk']}"
        for d in docs
    )

    try:
        respuesta = generate_rag_response(context, request.pregunta)
    except Exception as exc:
        logger.exception("Error al invocar LLM.")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Error en LLM: {exc}",
        )

    logger.info(
        "ask-ops: '%s...' → %d fuentes, modelo=%s",
        request.pregunta[:60],
        len(docs),
        cfg.llm_model,
    )

    return AskOpsResponse(
        pregunta=request.pregunta,
        respuesta=respuesta,
        fuentes=[
            SourceDocument(
                titulo=d["titulo"],
                categoria=d["categoria"],
                similitud=round(d["similitud"], 4),
                fragmento=d["contenido_chunk"][:1500] + (
                    "…" if len(d["contenido_chunk"]) > 1500 else ""
                ),
            )
            for d in docs
        ],
        modelo_llm=cfg.llm_model,
        modelo_embed=cfg.embed_model,
    )
