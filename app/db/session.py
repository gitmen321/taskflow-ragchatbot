"""
=============================================================================
app/db/session.py — Async Database Engine & Session Factory
=============================================================================

PURPOSE:
    Creates and manages the async connection pool to PostgreSQL. Every
    database operation in the app goes through the session created here.

HOW IT WORKS:
    SQLAlchemy's async mode uses two key objects:

    1. AsyncEngine — The connection pool manager. It maintains a pool of
       database connections and reuses them efficiently. Created once at
       startup, shared across the entire application.

    2. AsyncSession — A single "conversation" with the database. Each API
       request gets its own session (created by get_db_session), uses it
       for queries, and returns it to the pool when done.

LIFECYCLE:
    App Startup  → create_async_engine() creates the pool
    API Request  → get_db_session() yields a fresh session
    Request Done → session is closed, connection returns to pool
    App Shutdown → engine.dispose() closes all connections

WHY ASYNC?
    FastAPI is async. Using sync database calls would block the event loop,
    meaning one slow query would freeze ALL other requests. Async SQLAlchemy
    + asyncpg lets the event loop handle other requests while waiting for
    database responses.

USAGE:
    from app.db.session import get_db_session

    @router.get("/items")
    async def get_items(db: AsyncSession = Depends(get_db_session)):
        result = await db.execute(select(Item))
        return result.scalars().all()
=============================================================================
"""

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from app.core.config import get_settings

# ---------------------------------------------------------------------------
# Load settings to get the DATABASE_URL
# ---------------------------------------------------------------------------
settings = get_settings()

# ---------------------------------------------------------------------------
# Create the Async Engine (Connection Pool)
# ---------------------------------------------------------------------------
# - echo=False: Don't log every SQL query (set True for debugging).
# - pool_size=10: Maintain 10 persistent connections to Postgres.
# - max_overflow=20: Allow up to 20 additional connections during spikes.
# - pool_pre_ping=True: Test connections before using them. If Postgres
#     restarted, stale connections are automatically replaced.
# ---------------------------------------------------------------------------
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)

# ---------------------------------------------------------------------------
# Create the Session Factory
# ---------------------------------------------------------------------------
# async_sessionmaker is a factory that produces AsyncSession objects.
# - expire_on_commit=False: After committing, objects stay accessible
#     without needing to re-fetch them from the DB. This is important for
#     returning data in API responses AFTER the commit.
# ---------------------------------------------------------------------------
async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db_session():
    """
    FastAPI dependency that provides a database session per request.

    This is an async generator function. Here's what happens:

    1. `async_session_factory()` creates a new AsyncSession
    2. `yield session` gives it to the route handler
    3. The route handler does its work (queries, inserts, etc.)
    4. After the route handler finishes (or crashes), the `finally` block
       runs and closes the session, returning the connection to the pool.

    Yields:
        AsyncSession: A fresh database session for the current request.

    Example:
        @router.get("/tasks")
        async def list_tasks(db: AsyncSession = Depends(get_db_session)):
            result = await db.execute(select(DocumentChunk))
            return result.scalars().all()
    """
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()
