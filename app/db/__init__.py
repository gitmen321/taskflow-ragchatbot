"""
=============================================================================
app/db/__init__.py — Database Package Initializer
=============================================================================
Marks the 'db' directory as a Python package.

Modules:
    base.py          — SQLAlchemy declarative base class (all models inherit from it)
    session.py       — Async engine, connection pool, and session factory
    vector_store.py  — DocumentChunk ORM model and pgvector initialization
=============================================================================
"""
