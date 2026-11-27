"""
POST /api/v1/ingest/file  — Ingesta desde archivo PDF o Markdown (upload)
POST /api/v1/ingest/text  — Ingesta desde texto en body JSON
"""
from __future__ import annotations

import io
import logging
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from config import get_settings
from schemas.models import DocumentoCategoria, IngestResponse, IngestTextRequest
from services.embeddings import embed_documents
from services.vector_store import insert_chunks

logger = logging.getLogger(__name__)
router = APIRouter()


def _split_text(text: str) -> list[str]:
    cfg = get_settings()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=cfg.chunk_size,
        chunk_overlap=cfg.chunk_overlap,
        separators=["\n## ", "\n### ", "\n#### ", "\n\n", "\n- ", "\n", ". ", " ", ""],
    )
    return [c.strip() for c in splitter.split_text(text) if c.strip()]


def _pdf_to_text(data: bytes) -> str:
    reader = PdfReader(io.BytesIO(data))
    pages  = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(p for p in pages if p.strip())


def _ingest_content(
    titulo:         str,
    categoria:      str,
    contenido:      str,
    fuente_archivo: Optional[str],
    metadata:       dict,
) -> IngestResponse:
    cfg    = get_settings()
    chunks = _split_text(contenido)

    if not chunks:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="El contenido no produjo chunks válidos. Verifique el texto.",
        )

    embeddings = embed_documents(chunks)
    n = insert_chunks(titulo, categoria, chunks, embeddings, fuente_archivo, metadata)

    return IngestResponse(
        titulo=titulo,
        chunks_procesados=n,
        modelo_embedding=cfg.embed_model,
        mensaje=f"✅ '{titulo}' indexado exitosamente en {n} chunks.",
    )


@router.post(
    "/ingest/file",
    response_model=IngestResponse,
    summary="Indexar documento PDF o Markdown",
)
async def ingest_file(
    titulo:    str               = Form(..., description="Nombre identificador del documento"),
    categoria: DocumentoCategoria = Form(...),
    file:      UploadFile        = File(..., description="Archivo .pdf o .md"),
):
    allowed_ext = (".pdf", ".md", ".txt")
    if not any(file.filename.endswith(ext) for ext in allowed_ext):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Tipo no soportado: {file.filename}. Use PDF o Markdown.",
        )

    raw = await file.read()

    try:
        if file.filename.endswith(".pdf"):
            contenido = _pdf_to_text(raw)
        else:
            contenido = raw.decode("utf-8", errors="ignore")
    except Exception as exc:
        logger.exception("Error al leer archivo '%s'", file.filename)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    if len(contenido.strip()) < 50:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="El archivo no contiene texto extraíble suficiente.",
        )

    return _ingest_content(
        titulo=titulo,
        categoria=categoria.value,
        contenido=contenido,
        fuente_archivo=file.filename,
        metadata={"content_type": file.content_type},
    )


@router.post(
    "/ingest/text",
    response_model=IngestResponse,
    summary="Indexar texto directo (Markdown/plain text en JSON)",
)
async def ingest_text(request: IngestTextRequest):
    return _ingest_content(
        titulo=request.titulo,
        categoria=request.categoria.value,
        contenido=request.contenido,
        fuente_archivo=request.fuente_archivo,
        metadata=request.metadata_extra,
    )
