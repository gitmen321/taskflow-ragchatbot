"""
=============================================================================
app/api/routes/ingest.py — Data Ingestion Endpoint (STUB — Part 2)
=============================================================================

PURPOSE:
    Receives task data from the NestJS backend via webhook and processes
    it into the vector database. This is the entry point for the ETL
    (Extract, Transform, Load) pipeline.

CURRENT STATE:
    This is a STUB — it validates the request and returns a placeholder
    response. The full implementation (chunking, embedding, storing) will
    be added in Part 2.

ENDPOINT:
    POST /api/v1/ingest/document
    Auth: Requires x-api-key header

FULL IMPLEMENTATION (Part 2) WILL:
    1. Delete any existing chunks for this task_id (handle updates)
    2. Split the content into semantic chunks using LangChain
    3. Generate vector embeddings for each chunk
    4. Store chunks + embeddings + metadata in pgvector
=============================================================================
"""

import logging
from fastapi import APIRouter, Depends

from app.api.dependencies import verify_request
from app.models.schemas import IngestRequest, IngestResponse

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Create router with prefix and tags.
# All routes in this file will be mounted under /api/v1/ingest
# ---------------------------------------------------------------------------
router = APIRouter(
    prefix="/api/v1/ingest",
    tags=["Ingestion"],
    dependencies=[Depends(verify_request)],  # ALL routes require API key
)


@router.post(
    "/document",
    response_model=IngestResponse,
    summary="Ingest a task document",
    description="Receives task data from the NestJS backend. "
                "Chunks the content, generates embeddings, and stores them "
                "in the vector database. **Currently a stub — full implementation in Part 2.**",
)
async def ingest_document(request: IngestRequest) -> IngestResponse:
    """
    Ingests a task document into the vector database.

    STUB IMPLEMENTATION:
    Currently validates the request body and returns a placeholder response.
    The full ETL pipeline (chunk → embed → store) will be implemented in Part 2.

    Args:
        request (IngestRequest): The validated request body containing:
            - task_id: Unique identifier for the task
            - user_id: Owner of the task (for multi-tenancy)
            - content: The task text to be embedded
            - metadata: Optional status, priority, project_id

    Returns:
        IngestResponse: Confirmation with task_id and chunks_created count.
    """
    logger.info(
        f"[STUB] Received ingest request for task_id={request.task_id}, "
        f"user_id={request.user_id}, content_length={len(request.content)}"
    )

    # TODO [Part 2]: Implement the full ETL pipeline here:
    # 1. Delete existing chunks for this task_id (handle updates)
    # 2. chunk_texts = chunker.split(request.content)
    # 3. embeddings = embedding_service.embed(chunk_texts)
    # 4. Store chunks in the database with embeddings + metadata
    # 5. Return actual chunks_created count

    return IngestResponse(
        status="accepted",
        task_id=request.task_id,
        chunks_created=0,
        message="[STUB] Ingest endpoint ready. Full implementation in Part 2.",
    )
