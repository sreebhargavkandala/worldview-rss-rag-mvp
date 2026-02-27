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

# Architecture
