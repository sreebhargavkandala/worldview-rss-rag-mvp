# Worldview RSS → RAG Briefing System (MVP)

A minimal, production-oriented system that automatically ingests RSS feeds, stores structured article data in Postgres (Supabase), and generates citation-grounded briefs using a Retrieval-Augmented Generation (RAG) pipeline.

This system replaces manual ingestion and briefing workflows with an automated, deployable service.

---

# Overview

The system performs the following pipeline:

1. **Automatic RSS ingestion**
2. **Article extraction and cleaning**
3. **Deduplication and structured storage**
4. **Chunking and optional embedding (pgvector)**
5. **Time-bounded retrieval (last 72 hours only)**
6. **Structured brief generation with deterministic citations**

The architecture is designed to be minimal, scalable, and production-ready.

---

# Tech Stack

Backend:
- Python 3.13
- FastAPI
- SQLAlchemy

Database:
- Supabase Postgres
- pgvector extension

Data ingestion:
- feedparser
- trafilatura

LLM and embeddings:
- OpenAI API (pluggable)
- Graceful fallback if embeddings unavailable

Scheduling:
- APScheduler

Deployment-ready:
- Runs as a persistent API service

---


# How to Run

Follow these steps to run the system locally.

---

## 1. Clone the repository

```

git clone [https://github.com/sreebhargavkandala/worldview-rss-rag-mvp.git](https://github.com/sreebhargavkandala/worldview-rss-rag-mvp.git)
cd worldview-rss-rag-mvp

```

---

## 2. Create virtual environment

Windows:

```

python -m venv .venv
.venv\Scripts\activate

```

Mac/Linux:

```

python3 -m venv .venv
source .venv/bin/activate

```

---

## 3. Install dependencies

```

pip install -r requirements.txt

```

---

## 4. Create environment file

Create a file named `.env` in the project root.

Example:

```

DATABASE_URL=postgresql://postgres.projectref:PASSWORD@aws-region.pooler.supabase.com:6543/postgres

OPENAI_API_KEY=your_openai_key_here

OPENAI_EMBED_MODEL=text-embedding-3-small
OPENAI_CHAT_MODEL=gpt-4o-mini

ENABLE_SCHEDULER=false
INGEST_INTERVAL_MINUTES=15

```

Use your Supabase connection string.

---

## 5. Initialize database

Run:

```

python -m scripts.init_db

```

Expected output:

```

DB initialized (pgvector enabled, tables created).

```

---

## 6. Start backend server

```

uvicorn app.main:app --reload

```

Server will start at:


[http://127.0.0.1:8000/docs]

```

---

## 7. Run ingestion

Open a new terminal and run:

Windows PowerShell:

```

Invoke-WebRequest -Method POST [http://127.0.0.1:8000/ingest/run](http://127.0.0.1:8000/ingest/run)

```

Mac/Linux:

```

curl -X POST [http://127.0.0.1:8000/ingest/run](http://127.0.0.1:8000/ingest/run)

```

This will:

• fetch RSS feeds  
• extract article text  
• store articles in Postgres  
• generate embeddings  

---

## 8. Verify system health

```

[http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

```

Expected response:

```

{"status":"ok"}

```
