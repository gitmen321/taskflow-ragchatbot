# 🧠 TaskFlow RAG Chatbot — Project Explained Simply

---

## 1. The Big Picture — What Is This Project?

You already have a **TaskFlow** app — a task management system (like a to-do list on steroids). Users can create tasks, set priorities, mark them as done, etc. The backend for that is written in **NestJS** (Node.js/TypeScript).

**This new project** is a **separate AI-powered service** (a "microservice") that plugs INTO your existing TaskFlow app. Its job is simple:

> **Let users have a conversation with an AI chatbot that actually knows about THEIR tasks.**

Instead of the user scrolling through 100 tasks to find something, they can just ask:
- *"What are my high-priority tasks?"*
- *"What did I work on last week?"*
- *"Summarize what needs to be done for the authentication module."*

And the AI will give them a smart, natural-language answer based on their actual task data.

---

## 2. What Is an LLM? (The "AI Brain")

**LLM** stands for **Large Language Model**. Think of it as a very advanced autocomplete — but instead of completing one word, it can write entire paragraphs, answer questions, summarize text, and have conversations.

Examples of LLMs:
- **ChatGPT** (by OpenAI)
- **Llama 3** (by Meta — this is what we're using ✅)
- **Gemini** (by Google)

### How it works (simplified):
1. You give it some text (called a **prompt**)
2. It reads that text and generates a response
3. It doesn't "know" things like a database — it just predicts what text should come next, really really well

### The problem with using an LLM alone:
An LLM like Llama 3 knows general stuff (history, coding, science), but it has **zero idea** about YOUR specific tasks. If you ask it *"What are my pending tasks?"*, it would just make something up (this is called **hallucination**).

**That's where RAG comes in.** ⬇️

---

## 3. What Is RAG? (The Secret Sauce)

**RAG** stands for **Retrieval-Augmented Generation**. Let's break that down:

| Word | Meaning |
|------|---------|
| **Retrieval** | First, go *find* the relevant information from your database |
| **Augmented** | Then, *add* that information to the AI's prompt |
| **Generation** | Finally, the AI *generates* an answer using that information |

### Real-World Analogy 🎯

Imagine you're taking an **open-book exam**:
1. You read the question → *"What are the high-priority tasks?"*
2. You flip through your book (your task database) and find the relevant pages
3. You read those pages and write an answer in your own words

**Without RAG** = closed-book exam (the AI guesses and probably gets it wrong)
**With RAG** = open-book exam (the AI reads the actual data first, then answers accurately)

### How RAG works in our project (step by step):

```
User asks: "What needs to be done for the login feature?"
       │
       ▼
┌─────────────────────────────────┐
│  Step 1: EMBED the question     │  ← Turn the question into numbers
│  (convert text → numbers)       │     that a computer can compare
└─────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────┐
│  Step 2: SEARCH the database    │  ← Find tasks that are most
│  (find similar task chunks)     │     similar to the question
└─────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────┐
│  Step 3: BUILD a prompt         │  ← "Here are 5 relevant tasks.
│  (combine context + question)   │     Now answer the user's question."
└─────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────┐
│  Step 4: ASK the LLM            │  ← Send everything to the AI
│  (Llama 3 generates answer)     │     and get a smart answer
└─────────────────────────────────┘
       │
       ▼
    "You have 3 tasks related to login:
     1. Fix the JWT refresh logic (HIGH priority)
     2. Add Google OAuth2 (MEDIUM priority)
     3. Write login endpoint tests (LOW priority)"
```

---

## 4. What Are "Embeddings"? (Turning Words Into Numbers)

Computers don't understand text — they understand numbers. An **embedding** is a way to convert text into a list of numbers (called a **vector**) that captures the *meaning* of that text.

**Example:**
- "Fix the login bug" → `[0.23, -0.54, 0.87, 0.12, ...]` (384 numbers)
- "Repair authentication issue" → `[0.25, -0.51, 0.85, 0.14, ...]` (very similar numbers!)
- "Buy groceries" → `[0.91, 0.32, -0.67, 0.44, ...]` (very different numbers)

Because "Fix the login bug" and "Repair authentication issue" *mean* similar things, their number-lists are very close together. The computer can calculate this similarity mathematically.

**We're using a model called `all-MiniLM-L6-v2`** — a small, fast, free AI model that runs on your own computer (no API costs!) and converts text into 384-number vectors.

---

## 5. What Is pgvector? (The Special Database)

Normal databases are great at searching exact text: *"Find me a task with ID 55"*.

But we need something different — we need to search by **meaning**: *"Find me tasks that are about authentication"*. A task might say "Fix JWT refresh token logic" — that's about authentication, but the word "authentication" never appears.

**pgvector** is a plugin for PostgreSQL (a regular database) that adds the ability to search by similarity of vectors. It answers: *"Which stored vectors are closest to this new vector?"*

This is how we find relevant tasks even when the user's question uses completely different words than what's in the tasks.

---

## 6. What's Been Built So Far (**Phase 1** ✅)

Phase 1 is the **foundation** — like building the walls, floor, and plumbing of a house before putting in furniture. Here's what exists:

### Architecture Overview

```mermaid
graph LR
    A[User] --> B[TaskFlow<br/>NestJS Backend]
    B -->|x-api-key auth| C[RAG Chatbot<br/>FastAPI Microservice]
    C --> D[(PostgreSQL<br/>+ pgvector)]
    C --> E[Embedding Model<br/>all-MiniLM-L6-v2]
    C --> F[LLM<br/>Ollama / Llama 3]
    C --> G[(Redis<br/>Task Queue)]
```

### What each file does:

| Component | File | What It Does | Status |
|-----------|------|-------------|--------|
| **Config** | `app/core/config.py` | Reads settings (database URL, model names, etc.) from environment variables | ✅ Done |
| **Security** | `app/core/security.py` | Checks that only the NestJS backend can call this service (via a secret API key) | ✅ Done |
| **Database Connection** | `app/db/session.py` | Sets up the connection to PostgreSQL | ✅ Done |
| **Database Table** | `app/db/vector_store.py` | Defines the `document_chunks` table where task embeddings are stored | ✅ Done |
| **Data Schemas** | `app/models/schemas.py` | Defines the exact shape of requests and responses (validation) | ✅ Done |
| **API Dependencies** | `app/api/dependencies.py` | Reusable helpers for auth and database access in routes | ✅ Done |
| **Health Endpoint** | `app/api/routes/health.py` | `GET /health` — checks if the service + database are alive | ✅ Done |
| **Ingest Endpoint** | `app/api/routes/ingest.py` | `POST /api/v1/ingest/document` — placeholder, accepts data but doesn't process it yet | 🔲 Stub |
| **Chat Endpoint** | `app/api/routes/chat.py` | `POST /api/v1/chat/ask` — placeholder, returns a dummy response | 🔲 Stub |
| **Services** | `app/services/` | Empty — business logic will go here | 🔲 Empty |

### Key design decisions already made:

1. **Multi-tenancy**: Every database query is filtered by `user_id` — User A can never see User B's data, ever
2. **Async everything**: Uses async Python so one slow request doesn't freeze the whole service
3. **Service-to-service auth**: Only your NestJS backend can talk to this service (via `x-api-key` header)
4. **Free & local AI**: Uses models that run on your computer — no OpenAI API bills

---

## 7. What's Coming Next

### Phase 2 — Data Ingestion Pipeline (Next up 🔜)

*"Getting task data INTO the AI system"*

When a user creates/updates a task in TaskFlow, the NestJS backend will call our `/ingest/document` endpoint. This phase will build:

| Service | File | What It Does |
|---------|------|-------------|
| **Chunker** | `services/chunker.py` | Splits long task text into smaller pieces (chunks) — because the AI works better with smaller, focused pieces of text |
| **Embedding Service** | `services/embeddings.py` | Converts each chunk into a 384-number vector using `all-MiniLM-L6-v2` |
| **Ingest Logic** | Updated `routes/ingest.py` | The full pipeline: receive task → chunk it → embed it → store in database |

**Flow:**
```
NestJS sends task → Chunk the text → Convert to numbers → Store in pgvector
```

### Phase 3 — Chat & AI Responses (The exciting part 🚀)

*"Users actually talk to the AI"*

| Service | File | What It Does |
|---------|------|-------------|
| **Retriever** | `services/retriever.py` | Searches pgvector for the most relevant task chunks based on the user's question |
| **LLM Chain** | `services/llm_chain.py` | Constructs a prompt, sends it to Llama 3 (via Ollama), and returns the answer |
| **Chat Logic** | Updated `routes/chat.py` | The full RAG pipeline: embed question → find relevant tasks → ask AI → return answer |

**Flow:**
```
User asks question → Embed it → Search similar tasks → Build prompt → LLM answers
```

---

## 8. The Tech Stack (In Plain English)

| Technology | What It Is | Why We Use It |
|-----------|-----------|---------------|
| **Python** | Programming language | Best ecosystem for AI/ML work |
| **FastAPI** | Web framework | Fast, modern, built for APIs, has automatic documentation |
| **PostgreSQL + pgvector** | Database with vector search | Stores both regular data AND AI embeddings in one place |
| **LangChain** | AI framework | Makes it easy to chain together: text splitting → embedding → retrieval → LLM |
| **Ollama** | Local LLM runner | Runs Llama 3 on YOUR computer — free, private, no API keys |
| **Llama 3** | The AI brain | Meta's open-source LLM — powerful and free to use |
| **all-MiniLM-L6-v2** | Embedding model | Turns text into numbers — small, fast, runs on CPU |
| **Redis + Celery** | Background job queue | Will process embeddings in the background so the API stays fast |
| **SQLAlchemy** | Database toolkit | Lets us write Python code instead of raw SQL |

---

## 9. The Complete Story (TL;DR)

> You have a task management app (**TaskFlow**). You're building a **smart AI assistant** that lives alongside it. When users create tasks, those tasks get converted into numbers (embeddings) and stored in a special database (pgvector). When a user asks a question, we find the most relevant tasks using math, feed them to an AI (Llama 3), and the AI writes a human-friendly answer. All of this runs on your own computer for free.

**What's done:** The skeleton — database, security, API structure, and placeholder endpoints.

**What's next:** Phase 2 (store task data as embeddings) → Phase 3 (users chat with AI about their tasks).
