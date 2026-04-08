"""
=============================================================================
app/api/dependencies.py — Shared FastAPI Dependencies
=============================================================================

PURPOSE:
    Centralizes reusable dependencies that are injected into route handlers
    using FastAPI's Depends() system. This avoids duplicating the same
    boilerplate code (DB session setup, auth checks) in every route.

WHAT IS DEPENDENCY INJECTION (DI)?
    Instead of each route function creating its own database connection or
    calling security checks manually, FastAPI's DI system does it for you:

    1. You declare what a route NEEDS via function parameters + Depends()
    2. FastAPI automatically calls the dependency function BEFORE your route
    3. The result is passed to your route as an argument
    4. Cleanup (like closing DB sessions) happens AFTER the route responds

    Think of it like NestJS's @Injectable() services — same concept, different syntax.

DEPENDENCY CHAIN EXAMPLE:
    Request comes in → FastAPI sees the route needs:
    ├── verify_api_key (from security.py)  → validates x-api-key header
    ├── get_db_session (from session.py)   → creates async DB session
    └── get_settings (from config.py)      → returns cached config

    If verify_api_key fails → 403 error, route never runs.
    If all pass → route runs with all dependencies injected.

USAGE:
    from app.api.dependencies import get_db, verify_request

    @router.post("/endpoint")
    async def my_endpoint(
        db: AsyncSession = Depends(get_db),
        _: str = Depends(verify_request),
    ):
        # db is ready to use, request is already authenticated
        ...
=============================================================================
"""

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.security import verify_api_key
from app.db.session import get_db_session


# =============================================================================
# DATABASE SESSION DEPENDENCY
# =============================================================================

async def get_db(
    session: AsyncSession = Depends(get_db_session),
) -> AsyncSession:
    """
    Provides an async database session to route handlers.

    This is a thin wrapper around get_db_session(). Why the wrapper?
    - Cleaner import: routes import from one file (dependencies.py)
    - Future flexibility: we could add logging, metrics, or transaction
      management here without changing every route file.

    Args:
        session: Injected by FastAPI from get_db_session().

    Returns:
        AsyncSession: Ready-to-use database session.

    Example:
        @router.get("/items")
        async def list_items(db: AsyncSession = Depends(get_db)):
            result = await db.execute(select(Item))
            return result.scalars().all()
    """
    return session


# =============================================================================
# AUTHENTICATION DEPENDENCY
# =============================================================================

async def verify_request(
    api_key: str = Depends(verify_api_key),
) -> str:
    """
    Validates that the incoming request has a valid API key.

    Wrapper around verify_api_key() from security.py. Raises HTTPException
    (403) if the key is missing or invalid — the route handler never executes.

    Args:
        api_key: The validated API key (injected by verify_api_key).

    Returns:
        str: The validated API key string.
    """
    return api_key


# =============================================================================
# SETTINGS DEPENDENCY
# =============================================================================

async def get_app_settings(
    settings: Settings = Depends(get_settings),
) -> Settings:
    """
    Provides application settings to route handlers.

    Wrapper around get_settings() for consistent import patterns.

    Args:
        settings: Injected by FastAPI from get_settings().

    Returns:
        Settings: The application configuration object.
    """
    return settings
