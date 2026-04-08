"""
=============================================================================
app/api/routes/chat.py — Chat Query Endpoint (STUB — Part 3)
=============================================================================

PURPOSE:
    Handles user queries by retrieving relevant task context from the
    vector database and generating an AI-powered answer using an LLM.

CURRENT STATE:
    This is a STUB — it validates the request and returns a placeholder
    response. The full RAG implementation will be added in Part 3.

ENDPOINT:
    POST /api/v1/chat/ask
    Auth: Requires x-api-key header

FULL IMPLEMENTATION (Part 3) WILL:
    1. Embed the user's question using the same embedding model
    2. Search pgvector for the top-K most similar chunks (filtered by user_id)
    3. Construct a prompt with retrieved context + user question
    4. Send the prompt to the LLM (Ollama/Llama 3)
    5. Return the LLM's answer + source task IDs
=============================================================================
"""

import logging
from fastapi import APIRouter, Depends

from app.api.dependencies import verify_request
from app.models.schemas import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Create router with prefix and tags.
# All routes in this file will be mounted under /api/v1/chat
# ---------------------------------------------------------------------------
router = APIRouter(
    prefix="/api/v1/chat",
    tags=["Chat"],
    dependencies=[Depends(verify_request)],  # ALL routes require API key
)


@router.post(
    "/ask",
    response_model=ChatResponse,
    summary="Ask the AI assistant a question",
    description="Retrieves relevant task context from the vector database and "
                "generates an AI-powered answer. Filters by user_id for data "
                "isolation. **Currently a stub — full implementation in Part 3.**",
)
async def ask_question(request: ChatRequest) -> ChatResponse:
    """
    Processes a user's natural language question using RAG.

    STUB IMPLEMENTATION:
    Currently validates the request and returns a placeholder response.
    The full RAG pipeline will be implemented in Part 3.

    Args:
        request (ChatRequest): The validated request body containing:
            - user_id: ID of the user asking (from JWT, set by NestJS)
            - query: The natural language question
            - history: Previous conversation messages (optional)

    Returns:
        ChatResponse: The AI-generated answer and source task references.
    """
    logger.info(
        f"[STUB] Received chat query from user_id={request.user_id}: "
        f"'{request.query[:100]}...'"
    )

    # TODO [Part 3]: Implement the full RAG pipeline here:
    # 1. query_embedding = embedding_service.embed(request.query)
    # 2. relevant_chunks = retriever.search(query_embedding, user_id=request.user_id)
    # 3. context = assemble_context(relevant_chunks)
    # 4. answer = llm_chain.invoke(context, request.query, request.history)
    # 5. sources = extract_task_ids(relevant_chunks)
    # 6. Return ChatResponse(answer=answer, sources=sources)

    return ChatResponse(
        answer=(
            "[STUB] Chat endpoint is ready. The full RAG pipeline "
            "(embed → retrieve → generate) will be implemented in Part 3. "
            f"Your question was: '{request.query}'"
        ),
        sources=[],
    )
