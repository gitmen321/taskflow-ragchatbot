"""
=============================================================================
app/__init__.py — Root Application Package Initializer
=============================================================================
Marks the 'app' directory as a Python package.

Package Structure:
    app/
    ├── api/         — API routes and shared dependencies
    ├── core/        — Configuration and security
    ├── db/          — Database connection and ORM models
    ├── models/      — Pydantic schemas for request/response validation
    └── services/    — Business logic (embeddings, retriever, LLM chain)
=============================================================================
"""
