"""
=============================================================================
app/core/config.py — Centralized Application Configuration
=============================================================================

PURPOSE:
    This module defines all configuration settings for the microservice using
    Pydantic's BaseSettings. It reads values from environment variables (or a
    .env file) and provides type-safe, validated access throughout the app.

HOW IT WORKS:
    1. Pydantic's BaseSettings automatically reads environment variables.
    2. Variable names in the class map directly to env var names (case-insensitive).
    3. Default values are provided for development; override them in production
       via environment variables or your .env file.
    4. The get_settings() function uses @lru_cache to create a singleton —
       the .env file is read only ONCE, not on every request.

USAGE:
    from app.core.config import get_settings

    settings = get_settings()
    print(settings.DATABASE_URL)
=============================================================================
"""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    Each attribute corresponds to an environment variable. Pydantic validates
    the types at startup — if DATABASE_URL is missing, the app won't start
    (which is what we want: fail fast, not at runtime).
    """

    # -------------------------------------------------------------------------
    # DATABASE
    # -------------------------------------------------------------------------
    # Async PostgreSQL connection string used by SQLAlchemy.
    # Format: postgresql+asyncpg://<user>:<password>@<host>:<port>/<dbname>
    DATABASE_URL: str = "postgresql+asyncpg://taskflow:taskflow_secret@postgres:5432/taskflow_vectors"

    # -------------------------------------------------------------------------
    # REDIS
    # -------------------------------------------------------------------------
    # Redis connection URL. Used as Celery broker and for caching.
    REDIS_URL: str = "redis://redis:6379/0"

    # -------------------------------------------------------------------------
    # SECURITY
    # -------------------------------------------------------------------------
    # Shared secret between NestJS backend and this microservice.
    # Every incoming request must include this in the 'x-api-key' header.
    INTERNAL_API_KEY: str = "change-me-to-a-strong-random-string"

    # -------------------------------------------------------------------------
    # EMBEDDING MODEL
    # -------------------------------------------------------------------------
    # HuggingFace model identifier. Downloaded automatically on first run.
    # 'all-MiniLM-L6-v2' produces 384-dimensional vectors, ~80MB download.
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2"

    # Must match the chosen model's output dimension.
    EMBEDDING_DIMENSION: int = 384

    # -------------------------------------------------------------------------
    # LLM (via Ollama)
    # -------------------------------------------------------------------------
    # Ollama runs LLMs locally. 'host.docker.internal' lets Docker containers
    # reach services running on the host machine.
    OLLAMA_BASE_URL: str = "http://host.docker.internal:11434"
    LLM_MODEL_NAME: str = "llama3"

    # -------------------------------------------------------------------------
    # RAG PARAMETERS
    # -------------------------------------------------------------------------
    # Number of document chunks retrieved per query for LLM context.
    VECTOR_SEARCH_TOP_K: int = 5

    # Text splitting: max characters per chunk, and overlap between chunks.
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200

    # -------------------------------------------------------------------------
    # APPLICATION
    # -------------------------------------------------------------------------
    APP_ENV: str = "development"
    APP_PORT: int = 8000
    LOG_LEVEL: str = "info"

    # -------------------------------------------------------------------------
    # Pydantic Settings Configuration
    # -------------------------------------------------------------------------
    # This tells Pydantic to read from a .env file in the project root.
    # 'extra = "ignore"' means it won't crash if .env has vars we don't define.
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache()
def get_settings() -> Settings:
    """
    Returns a cached singleton of the Settings object.

    Why @lru_cache?
        Without it, every call to get_settings() would re-read the .env file
        and re-parse all variables. With caching, this happens exactly once.
        All subsequent calls return the same object from memory.

    Returns:
        Settings: The validated application configuration.
    """
    return Settings()
