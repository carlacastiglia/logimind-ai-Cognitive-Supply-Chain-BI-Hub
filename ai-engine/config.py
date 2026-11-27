from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Base de datos
    database_url: str = "postgresql://logimind:logimind_secret@localhost:5432/logimind_db"

    # Ollama
    ollama_base_url: str = "http://localhost:11434"
    embed_model: str = "nomic-embed-text"
    llm_model: str = "llama3.2:1b"

    # RAG
    chunk_size: int = 900
    chunk_overlap: int = 140
    rag_k_results: int = 6

    # ML
    anomaly_contamination: float = 0.05
    anomaly_lookback_days: int = 90


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
