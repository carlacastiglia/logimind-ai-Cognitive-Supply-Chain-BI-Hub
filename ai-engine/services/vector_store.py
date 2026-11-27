"""
Operaciones CRUD sobre la tabla documentos_logisticos (pgvector).
Se gestiona la tabla directamente (sin capa langchain-postgres)
para mantener el esquema estrella limpio y controlado.
"""
from __future__ import annotations

import json
import logging
from typing import Optional

import psycopg2.extras

from services.db import DBConnection

logger = logging.getLogger(__name__)


def insert_chunks(
    titulo:         str,
    categoria:      str,
    chunks:         list[str],
    embeddings:     list[list[float]],
    fuente_archivo: Optional[str],
    metadata:       dict,
) -> int:
    """Inserta chunks con sus embeddings en documentos_logisticos."""
    rows = [
        (
            titulo,
            categoria,
            chunk,
            idx,
            fuente_archivo,
            str(emb),
            json.dumps({**metadata, "chunk_index": idx, "total_chunks": len(chunks)}),
        )
        for idx, (chunk, emb) in enumerate(zip(chunks, embeddings))
    ]

    with DBConnection() as conn:
        cur = conn.cursor()
        # Elimina chunks anteriores del mismo documento (re-ingest idempotente)
        cur.execute(
            "DELETE FROM documentos_logisticos WHERE titulo = %s AND fuente_archivo = %s",
            (titulo, fuente_archivo),
        )
        psycopg2.extras.execute_values(
            cur,
            """
            INSERT INTO documentos_logisticos
                (titulo, categoria, contenido_chunk, chunk_index,
                 fuente_archivo, embedding, metadata)
            VALUES %s
            """,
            rows,
            template="(%s, %s, %s, %s, %s, %s::vector, %s::jsonb)",
        )

    logger.info("Insertados %d chunks para '%s'.", len(rows), titulo)
    return len(rows)


def search_similar(
    query_embedding: list[float],
    k:               int = 4,
    categoria:       Optional[str] = None,
) -> list[dict]:
    """Búsqueda por similitud coseno sobre la columna embedding."""
    vec = str(query_embedding)

    with DBConnection() as conn:
        cur = conn.cursor()
        if categoria:
            cur.execute(
                """
                SELECT titulo, categoria, contenido_chunk, fuente_archivo,
                       1 - (embedding <=> %s::vector) AS similitud
                FROM documentos_logisticos
                WHERE categoria = %s
                ORDER BY embedding <=> %s::vector
                LIMIT %s
                """,
                (vec, categoria, vec, k),
            )
        else:
            cur.execute(
                """
                SELECT titulo, categoria, contenido_chunk, fuente_archivo,
                       1 - (embedding <=> %s::vector) AS similitud
                FROM documentos_logisticos
                ORDER BY embedding <=> %s::vector
                LIMIT %s
                """,
                (vec, vec, k),
            )
        rows = cur.fetchall()

    return [
        {
            "titulo":          r[0],
            "categoria":       r[1],
            "contenido_chunk": r[2],
            "fuente_archivo":  r[3],
            "similitud":       float(r[4]),
        }
        for r in rows
    ]


def count_documents() -> int:
    with DBConnection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM documentos_logisticos")
        return cur.fetchone()[0]
