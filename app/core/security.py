"""
=============================================================================
app/core/security.py — Service-to-Service API Key Authentication
=============================================================================

PURPOSE:
    Protects ALL microservice endpoints (except /health) from unauthorized
    access. Only your NestJS backend should be able to call this service.

HOW IT WORKS:
    1. Your NestJS backend includes a shared secret in the 'x-api-key' HTTP
       header with every request it makes to this microservice.
    2. This module extracts that header and compares it to INTERNAL_API_KEY
       from our environment configuration.
    3. If the key is missing or wrong → 403 Forbidden (request blocked).
    4. If the key matches → request proceeds to the route handler.

WHY NOT JWT?
    This is service-to-service auth (machine-to-machine), not user auth.
    A simple shared API key is standard practice here because:
    - Both services are in the same private network (Docker bridge).
    - The NestJS backend already handles user JWT verification.
    - API keys are simpler and faster than JWT verification.

USAGE:
    From route files, add verify_api_key as a dependency:

    @router.post("/endpoint")
    async def my_endpoint(api_key: str = Depends(verify_api_key)):
        ...  # Only runs if x-api-key header is valid
=============================================================================
"""

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader
from app.core.config import Settings, get_settings

# ---------------------------------------------------------------------------
# Define the API key header scheme.
# FastAPI will look for 'x-api-key' in incoming request headers.
# auto_error=False means WE handle the error message, not FastAPI's default.
# ---------------------------------------------------------------------------
api_key_header = APIKeyHeader(
    name="x-api-key",
    auto_error=False,
    description="Service-to-service authentication key. Must match INTERNAL_API_KEY."
)


async def verify_api_key(
    api_key: str | None = Security(api_key_header),
    settings: Settings = Depends(get_settings),
) -> str:
    """
    FastAPI dependency that validates the x-api-key header.

    This function is injected into route handlers via Depends(). FastAPI
    calls it automatically before the route handler executes.

    Args:
        api_key: The value from the 'x-api-key' header (extracted by FastAPI).
        settings: Application settings (injected by FastAPI's DI system).

    Returns:
        str: The validated API key string (useful for logging if needed).

    Raises:
        HTTPException(403): If the API key is missing or doesn't match.
            - Missing key: "API key is required"
            - Wrong key:   "Invalid API key"
    """
    # Case 1: No x-api-key header was sent at all
    if api_key is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="API key is required. Include 'x-api-key' header.",
        )

    # Case 2: Header exists but value doesn't match our secret
    if api_key != settings.INTERNAL_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key.",
        )

    # Case 3: Valid key — let the request through
    return api_key
