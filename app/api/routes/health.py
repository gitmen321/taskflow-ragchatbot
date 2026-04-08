"""
=============================================================================
app/api/routes/health.py — Health Check Endpoint
=============================================================================

PURPOSE:
    Provides a public endpoint for monitoring the service's health.
    Used by Docker HEALTHCHECK, load balancers, Kubernetes probes, and
    manual verification (curl/Postman).

SECURITY:
    This is the ONLY endpoint that does NOT require an API key.
    Reason: Docker and orchestrators need to check health without
    knowing service secrets. It exposes no sensitive data.

ENDPOINT:
    GET /health
    Response: { "status": "healthy", "database": "connected", "version": "0.1.0" }
=============================================================================
"""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db
from app.models.schemas import HealthResponse

# ---------------------------------------------------------------------------
# Create a router for health-related endpoints.
# 'tags' groups endpoints in the Swagger UI documentation.
# ---------------------------------------------------------------------------
router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Service Health Check",
    description="Returns the service status and database connectivity. "
                "No authentication required.",
)
async def health_check(db: AsyncSession = Depends(get_db)) -> HealthResponse:
    """
    Checks if the service is running and can connect to the database.

    What it does:
    1. Attempts a simple SQL query (SELECT 1) against PostgreSQL.
    2. If the query succeeds → database is "connected".
    3. If the query fails → database is "disconnected" (but service is still "degraded").
    4. Returns the status as a JSON response.

    Args:
        db: Async database session (injected by FastAPI).

    Returns:
        HealthResponse: JSON with status, database connectivity, and version.

    Status Meanings:
        - "healthy": Service is running AND database is connected.
        - "degraded": Service is running BUT database is unreachable.
    """
    db_status = "disconnected"

    try:
        # Execute a trivial query to test the database connection.
        # 'SELECT 1' is the lightest possible query — it doesn't
        # read any tables, just confirms Postgres is responding.
        await db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception:
        # Database is unreachable. Log this in production.
        # We don't crash — the service itself is still running.
        db_status = "disconnected"

    return HealthResponse(
        status="healthy" if db_status == "connected" else "degraded",
        database=db_status,
        version="0.1.0",
    )
