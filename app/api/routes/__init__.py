"""
=============================================================================
app/api/routes/__init__.py — Routes Package Initializer
=============================================================================
Marks the 'routes' directory as a Python package.

Modules:
    health.py  — GET /health (public, no auth)
    ingest.py  — POST /api/v1/ingest/document (requires x-api-key)
    chat.py    — POST /api/v1/chat/ask (requires x-api-key)
=============================================================================
"""
