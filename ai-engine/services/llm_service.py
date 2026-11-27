"""Interacción con el LLM local via LangChain-Ollama."""
from __future__ import annotations

import logging
from functools import lru_cache

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama

from config import get_settings

logger = logging.getLogger(__name__)

_RAG_SYSTEM = """\
Eres un asistente especializado en operaciones logísticas para TransAndes Logistics.
Responde EXCLUSIVAMENTE con base en el contexto documental suministrado.

Reglas:
1. Cita el documento, artículo o sección exacta en cada afirmación relevante.
2. Si el contexto no contiene la información, responde: "El contexto disponible no \
cubre este punto. Consulte directamente el área de Operaciones."
3. Para penalidades o compensaciones, incluye el cálculo numérico cuando sea posible.
4. Para procedimientos, lista los pasos en orden numerado.
5. Responde en español, tono profesional y directo.\
"""

_ANOMALY_SYSTEM = """\
Eres un analista de operaciones logísticas senior en TransAndes Logistics.
Recibirás datos estructurados de anomalías detectadas por Isolation Forest sobre KPIs operativos.

Redacta un RESUMEN EJECUTIVO de máximo 300 palabras que:
1. Identifique claramente qué transportista(s) y corredor(es) presentan desvíos.
2. Cuantifique el impacto: ratio de demora sobre SLA y desvío de costos.
3. Correlacione los hallazgos con cláusulas contractuales o protocolos disponibles.
4. Proponga 2-3 acciones correctivas inmediatas priorizadas.
Usa formato con subtítulos: "Hallazgos", "Impacto Operativo", "Acciones Recomendadas".\
"""


@lru_cache(maxsize=1)
def _get_llm() -> ChatOllama:
    cfg = get_settings()
    return ChatOllama(
        model=cfg.llm_model,
        base_url=cfg.ollama_base_url,
        temperature=0.1,
        num_predict=512,
    )


def generate_rag_response(context: str, question: str) -> str:
    llm = _get_llm()
    messages = [
        SystemMessage(content=_RAG_SYSTEM),
        HumanMessage(content=f"CONTEXTO DOCUMENTAL:\n{context}\n\nCONSULTA: {question}"),
    ]
    response = llm.invoke(messages)
    return response.content


def generate_anomaly_summary(anomaly_data: str, doc_context: str = "") -> str:
    llm = _get_llm()
    prompt = f"DATOS DE ANOMALÍAS DETECTADAS (Isolation Forest):\n{anomaly_data}"
    if doc_context:
        prompt += f"\n\nCONTEXTO CONTRACTUAL Y PROTOCOLOS RELEVANTES:\n{doc_context}"
    prompt += "\n\nRedacta el resumen ejecutivo:"

    messages = [
        SystemMessage(content=_ANOMALY_SYSTEM),
        HumanMessage(content=prompt),
    ]
    response = llm.invoke(messages)
    return response.content
