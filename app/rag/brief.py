from __future__ import annotations

import datetime as dt
from sqlalchemy import text

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from ..config import Settings
from ..db import make_engine, make_session_factory
from ..utils.time import utcnow

SYSTEM_PROMPT = """You are a briefing assistant.
Rules:
- Use ONLY the provided context excerpts.
- Every bullet MUST end with a citation in the exact format: (URL | TIMESTAMP)
- TIMESTAMP must be ISO8601 with Z, e.g. 2026-02-26T10:15:00Z
- If the context is insufficient, say exactly: "Insufficient evidence in retrieved sources to answer."
- Do not add facts not present in the excerpts.
"""

def _isoz(d: dt.datetime) -> str:
    return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
def _chat(client: OpenAI, model: str, system: str, user: str) -> str:
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        temperature=0.2,
    )
    return resp.choices[0].message.content or ""

def _validate_citations(text_out: str) -> bool:
    lines = [l.strip() for l in text_out.splitlines() if l.strip()]
    bullets = [l for l in lines if l.startswith("-")]
    if not bullets:
        return False
    for l in bullets:
        if not l.endswith("Z)"):
            return False
        if " | " not in l or "(" not in l or ")" not in l:
            return False
    return True

def generate_red_sea_brief(settings: Settings) -> dict:
    if not settings.openai_api_key:
        return {"status": "error", "error": "OPENAI_API_KEY missing"}

    engine = make_engine(settings.database_url)
    Session = make_session_factory(engine)

    now = utcnow()
    lookback = now - dt.timedelta(hours=settings.rag_lookback_hours)

    client = OpenAI(api_key=settings.openai_api_key)
    q = "Red Sea maritime disruptions in the last 72 hours"
    qvec = client.embeddings.create(model=settings.openai_embed_model, input=[q]).data[0].embedding

    with Session() as session:
        rows = session.execute(
            text(
                """
                SELECT a.url, a.published_at, c.chunk_text,
                       1 - (c.embedding <=> :qvec::vector) AS score
                FROM article_chunks c
                JOIN articles a ON a.id = c.article_id
                WHERE a.status = 'ready'
                  AND a.published_at >= :since
                  AND c.embedding IS NOT NULL
                ORDER BY c.embedding <=> :qvec::vector
                LIMIT :k
                """
            ),
            {"qvec": qvec, "since": lookback, "k": settings.rag_top_k},
        ).all()

    if not rows:
        return {"status": "ok", "brief": "Insufficient evidence in retrieved sources to answer.", "sources": []}

    sources = []
    ctx_blocks = []
    for url, published_at, chunk_text, score in rows:
        ts = _isoz(published_at)
        sources.append({"url": url, "published_at": ts, "score": float(score)})
        ctx_blocks.append(f"[SOURCE] {url} | {ts}\n{chunk_text}\n")

    context = "\n---\n".join(ctx_blocks)
    if len(context) > settings.rag_max_chars_context:
        context = context[: settings.rag_max_chars_context]

    user_prompt = f"""Task:
Summarise key developments on Red Sea maritime disruptions in the last 72 hours.

Output:
- 5–10 bullet points.
- Every bullet MUST end with: (URL | TIMESTAMP)

Context excerpts:
{context}
"""

    out = _chat(client, settings.openai_model, SYSTEM_PROMPT, user_prompt).strip()

    if out == "Insufficient evidence in retrieved sources to answer.":
        return {"status": "ok", "brief": out, "sources": sources}

    if not _validate_citations(out):
        return {
            "status": "ok",
            "brief": "Insufficient evidence in retrieved sources to answer.",
            "sources": sources,
            "note": "generation_failed_citation_validation",
        }

    return {"status": "ok", "brief": out, "sources": sources}