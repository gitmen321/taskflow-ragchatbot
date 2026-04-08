"""
=============================================================================
app/models/schemas.py — Pydantic Request/Response Schemas
=============================================================================

PURPOSE:
    Defines the data contracts for ALL API endpoints. Every incoming request
    is validated against these schemas (bad data → automatic 422 error),
    and every outgoing response is serialized through them.

WHY PYDANTIC?
    FastAPI uses Pydantic natively. Benefits:
    - Automatic type validation (string must be string, not number)
    - Automatic OpenAPI documentation (shown in /docs Swagger UI)
    - Serialization (Python objects → JSON) and deserialization (JSON → Python)
    - IDE autocomplete and type checking

NAMING CONVENTION:
    - *Request: Incoming data from the NestJS backend
    - *Response: Outgoing data back to the NestJS backend
    - *Base: Shared fields (if needed for inheritance)

API CONTRACTS:
    These schemas match the API Interface Design in the design document:
    - POST /api/v1/ingest/document → IngestRequest / IngestResponse
    - POST /api/v1/chat/ask        → ChatRequest / ChatResponse
    - GET  /health                  → HealthResponse
=============================================================================
"""

from pydantic import BaseModel, Field


# =============================================================================
# INGEST SCHEMAS (Data Ingestion Pipeline — Part 2)
# =============================================================================

class TaskMetadata(BaseModel):
    """
    Optional metadata attached to a task.

    These fields are stored as JSONB in the database and can be used
    as additional filters during similarity search. For example, you
    could filter to only search HIGH priority tasks.

    Attributes:
        status: Current task status (e.g., "IN_PROGRESS", "DONE", "TODO").
        priority: Task priority level (e.g., "HIGH", "MEDIUM", "LOW").
        project_id: Which project this task belongs to (optional grouping).
    """
    status: str | None = Field(
        default=None,
        example="IN_PROGRESS",
        description="Current task status",
    )
    priority: str | None = Field(
        default=None,
        example="HIGH",
        description="Task priority level",
    )
    project_id: str | None = Field(
        default=None,
        example="project-uuid-456",
        description="ID of the project this task belongs to",
    )


class IngestRequest(BaseModel):
    """
    Request payload for POST /api/v1/ingest/document

    Sent by the NestJS backend when a task is created or updated.
    The 'content' field is what gets chunked, embedded, and stored.

    Example:
        {
            "task_id": "task-id-55",
            "user_id": "uuid-1234",
            "content": "Implement granular token revocation for the logout route",
            "metadata": {"status": "IN_PROGRESS", "priority": "HIGH"}
        }
    """
    task_id: str = Field(
        ...,  # ... means REQUIRED (no default)
        min_length=1,
        example="task-id-55",
        description="Unique task identifier from the TaskFlow database",
    )
    user_id: str = Field(
        ...,
        min_length=1,
        example="uuid-1234",
        description="User ID who owns this task (for multi-tenancy)",
    )
    content: str = Field(
        ...,
        min_length=1,
        example="Implement granular token revocation for the logout route...",
        description="The task text content to be embedded and stored",
    )
    metadata: TaskMetadata | None = Field(
        default=None,
        description="Optional task metadata (status, priority, etc.)",
    )


class IngestResponse(BaseModel):
    """
    Response payload for POST /api/v1/ingest/document

    Confirms that the task data was successfully ingested.

    Example:
        {
            "status": "success",
            "task_id": "task-id-55",
            "chunks_created": 3,
            "message": "Task ingested and embedded successfully"
        }
    """
    status: str = Field(
        default="success",
        description="Processing status",
    )
    task_id: str = Field(
        ...,
        description="The task ID that was processed",
    )
    chunks_created: int = Field(
        default=0,
        description="Number of text chunks created from this task's content",
    )
    message: str = Field(
        default="Task ingested successfully",
        description="Human-readable status message",
    )


# =============================================================================
# CHAT SCHEMAS (Query & Retrieval Pipeline — Part 3)
# =============================================================================

class ChatMessage(BaseModel):
    """
    A single message in the conversation history.

    Used to provide context from previous turns in the conversation.
    The LLM can reference these to understand follow-up questions.

    Attributes:
        role: "user" for human messages, "assistant" for AI responses.
        content: The text content of the message.
    """
    role: str = Field(
        ...,
        description="Message role: 'user' or 'assistant'",
        example="user",
    )
    content: str = Field(
        ...,
        description="The message text",
        example="What are my pending tasks?",
    )


class ChatRequest(BaseModel):
    """
    Request payload for POST /api/v1/chat/ask

    Sent by the NestJS backend when a user asks the chatbot a question.
    The user_id is extracted from the JWT by NestJS (not from the user
    directly) — this prevents users from querying other users' data.

    Example:
        {
            "user_id": "uuid-1234",
            "query": "What needs to be done for the authentication module?",
            "history": [
                {"role": "user", "content": "Show me my tasks"},
                {"role": "assistant", "content": "Here are your tasks..."}
            ]
        }
    """
    user_id: str = Field(
        ...,
        min_length=1,
        example="uuid-1234",
        description="User ID (from JWT, set by NestJS, NOT by the end user)",
    )
    query: str = Field(
        ...,
        min_length=1,
        example="What needs to be done for the authentication module?",
        description="The user's natural language question",
    )
    history: list[ChatMessage] = Field(
        default_factory=list,
        description="Previous conversation messages for context (optional)",
    )


class ChatResponse(BaseModel):
    """
    Response payload for POST /api/v1/chat/ask

    Contains the LLM-generated answer and references to source tasks.

    Example:
        {
            "answer": "Based on your tasks, you need to implement...",
            "sources": ["task-id-55", "task-id-12"]
        }
    """
    answer: str = Field(
        ...,
        description="The AI-generated answer based on retrieved task context",
    )
    sources: list[str] = Field(
        default_factory=list,
        description="List of task IDs that were used as context for the answer",
    )


# =============================================================================
# HEALTH CHECK SCHEMA
# =============================================================================

class HealthResponse(BaseModel):
    """
    Response payload for GET /health

    Used by Docker health checks and monitoring tools to verify
    the service is running and its dependencies are connected.

    Example:
        {
            "status": "healthy",
            "database": "connected",
            "version": "0.1.0"
        }
    """
    status: str = Field(
        default="healthy",
        description="Overall service health status",
    )
    database: str = Field(
        default="unknown",
        description="Database connection status",
    )
    version: str = Field(
        default="0.1.0",
        description="Application version",
    )
