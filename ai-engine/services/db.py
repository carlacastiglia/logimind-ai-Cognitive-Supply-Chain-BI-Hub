"""
Capa de acceso a PostgreSQL compartida por todos los servicios.
Usa ThreadedConnectionPool para reutilizar conexiones en uvicorn workers.
"""
from __future__ import annotations

import logging
from urllib.parse import urlparse

import psycopg2
import psycopg2.extras
from psycopg2.pool import ThreadedConnectionPool

from config import get_settings

logger = logging.getLogger(__name__)

_pool: ThreadedConnectionPool | None = None


def _parse_url(url: str) -> dict:
    p = urlparse(url)
    return {
        "host":     p.hostname,
        "port":     p.port or 5432,
        "user":     p.username,
        "password": p.password,
        "dbname":   p.path.lstrip("/"),
    }


def get_pool() -> ThreadedConnectionPool:
    global _pool
    if _pool is None:
        cfg = _parse_url(get_settings().database_url)
        _pool = ThreadedConnectionPool(minconn=2, maxconn=10, **cfg)
        logger.info("Pool de conexiones PostgreSQL inicializado.")
    return _pool


class DBConnection:
    """Context manager que toma/devuelve conexión del pool."""

    def __enter__(self) -> psycopg2.extensions.connection:
        self.conn = get_pool().getconn()
        return self.conn

    def __exit__(self, exc_type, *_):
        if exc_type:
            self.conn.rollback()
        else:
            self.conn.commit()
        get_pool().putconn(self.conn)


def bulk_update_anomaly_scores(records: list[tuple[bool, float, int]]) -> None:
    """Actualiza es_anomalia y score_anomalia en fact_envios.

    Args:
        records: lista de (es_anomalia, score_anomalia, envio_id)
    """
    if not records:
        return
    with DBConnection() as conn:
        cur = conn.cursor()
        psycopg2.extras.execute_values(
            cur,
            """
            UPDATE fact_envios AS fe
            SET es_anomalia    = data.es_anomalia,
                score_anomalia = data.score
            FROM (VALUES %s) AS data(es_anomalia, score, envio_id)
            WHERE fe.envio_id = data.envio_id
            """,
            records,
            template="(%s::boolean, %s::numeric, %s::integer)",
            page_size=500,
        )
        logger.info("Actualización de scores de anomalía: %d registros.", len(records))
