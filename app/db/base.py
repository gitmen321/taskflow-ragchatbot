"""
=============================================================================
app/db/base.py — SQLAlchemy Declarative Base
=============================================================================

PURPOSE:
    Provides the base class that ALL database models (ORM classes) inherit from.
    SQLAlchemy uses this base to track which Python classes map to which
    database tables.

HOW IT WORKS:
    DeclarativeBase is SQLAlchemy 2.0's modern way to define the base class.
    When you write:

        class DocumentChunk(Base):
            __tablename__ = "document_chunks"
            id = Column(...)

    SQLAlchemy registers 'DocumentChunk' in Base's internal registry.
    When we call `Base.metadata.create_all()`, it creates tables for ALL
    registered models at once.

WHY A SEPARATE FILE?
    To avoid circular imports. Both session.py and vector_store.py need to
    reference the same Base class. Putting it in its own file means both
    can import from here without importing each other.
=============================================================================
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    SQLAlchemy declarative base class.

    All ORM models inherit from this. It provides:
    - .metadata: Access to table definitions for schema creation/migration
    - .__tablename__: Convention for mapping class names to table names
    - Type mapping registry for custom column types (like pgvector's Vector)
    """
    pass
