"""Interacción con el LLM local via LangChain-Ollama."""
from __future__ import annotations

import logging
from functools import lru_cache

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama

from config import get_settings

logger = logging.getLogger(__name__)

_RAG_SYSTEM = """\
Eres un asistente de operaciones logísticas para TransAndes Logistics.
Responde usando ÚNICAMENTE la información presente en el CONTEXTO.

Reglas:
1. Si el contexto contiene líneas o secciones relacionadas con el tema consultado (aunque el título o viñeta incluya términos adicionales, como "Alta Montaña y Frontera"), extrae y resume esa información tal como figura en el texto.
2. Cita el título del documento y la sección en tu respuesta.
3. Solo si NO hay absolutamente ninguna información relacionada en el contexto, responde: "El contexto disponible no cubre este punto. Consulte directamente el área de Operaciones."
4. No inventes datos ni agregues información externa al contexto.
5. Responde en español, de forma clara y concisa.\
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
        temperature=0.0,
        num_ctx=4096,
        num_predict=450,
    )


def generate_rag_response(context: str, question: str) -> str:
    llm = _get_llm()
    messages = [
        SystemMessage(content=_RAG_SYSTEM),
        HumanMessage(
            content=(
                f"CONTEXTO:\n{context}\n\n"
                f"PREGUNTA: {question}\n\n"
                "Extrae la respuesta directamente del CONTEXTO si existe información vinculada."
            )
        ),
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
