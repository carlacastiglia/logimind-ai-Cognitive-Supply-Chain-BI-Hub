"""POST /api/v1/analyze-anomalies — Detección ML + resumen ejecutivo LLM."""
from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, status

from config import get_settings
from schemas.models import AnomalyRequest, AnomalyResponse
from services.anomaly_detector import run_anomaly_pipeline

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/analyze-anomalies",
    response_model=AnomalyResponse,
    summary="Detección de anomalías operativas con Isolation Forest + resumen LLM",
)
async def analyze_anomalies(request: AnomalyRequest):
    cfg = get_settings()

    try:
        result = run_anomaly_pipeline(
            lookback_days=request.lookback_days,
            corredor_filtro=request.corredor_filtro,
            transportista_filtro=request.transportista_filtro,
            contamination=cfg.anomaly_contamination,
            actualizar_bd=request.actualizar_bd,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    except Exception as exc:
        logger.exception("Error en pipeline de detección de anomalías.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno: {exc}",
        )

    logger.info(
        "analyze-anomalies: %d/%d envíos anómalos (lookback=%dd).",
        result["anomalias_detectadas"],
        result["total_envios_analizados"],
        request.lookback_days,
    )

    return AnomalyResponse(**result)
