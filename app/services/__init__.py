"""
=============================================================================
app/services/__init__.py — Services Package Initializer
=============================================================================
Marks the 'services' directory as a Python package.
Business logic modules will be added in Parts 2 and 3:

Part 2 (Data Ingestion):
    embeddings.py  — HuggingFace embedding model loading and vectorization
    chunker.py     — Text splitting with LangChain RecursiveCharacterTextSplitter

Part 3 (Query & Chat):
    retriever.py   — pgvector similarity search with user_id filtering
    llm_chain.py   — LangChain prompt construction and Ollama LLM invocation
=============================================================================
"""
