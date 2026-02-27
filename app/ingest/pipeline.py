from __future__ import annotations

import datetime as dt
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError

from ..config import Settings
from ..db import make_engine, make_session_factory
from ..models import Article, ArticleChunk
from ..utils.hashing import canonicalize_url, sha256_hex, normalize_text
from ..utils.time import utcnow, ensure_utc
from ..utils.text import chunk_text
from ..embeddings import make_client, embed_texts
from .rss import parse_feed
from .extract import fetch_and_extract

def _topic_match(keywords: list[str], title: str, body: str) -> bool:
    if not keywords:
        return True
    hay = normalize_text(f"{title} {body}")
    return any(normalize_text(k) in hay for k in keywords)

def _advisory_lock(session, lock_key: int) -> bool:
    q = session.execute(text("SELECT pg_try_advisory_lock(:k)"), {"k": lock_key}).scalar()
    return bool(q)

def _advisory_unlock(session, lock_key: int) -> None:
    session.execute(text("SELECT pg_advisory_unlock(:k)"), {"k": lock_key})

def run_ingestion(settings: Settings) -> dict:
    if not settings.database_url:
        raise RuntimeError("DATABASE_URL missing")
    if not settings.rss_feeds:
        raise RuntimeError("RSS_FEEDS missing")

    engine = make_engine(settings.database_url)
    Session = make_session_factory(engine)

    client = make_client(settings.openai_api_key) if settings.openai_api_key else None

    inserted_articles = 0
    updated_text = 0
    embedded_chunks = 0
    skipped_dupe = 0

    lock_key = 424242

    with Session() as session:
        if not _advisory_lock(session, lock_key):
            return {"status": "skipped", "reason": "lock_not_acquired"}

        try:
            for feed in settings.rss_feeds:
                items = parse_feed(feed)
                for it in items:
                    url = canonicalize_url(it["url"])
                    url_hash = sha256_hex(url)

                    article = Article(
                        source=it["source"][:255],
                        feed_url=feed,
                        title=it["title"],
                        url=url,
                        url_hash=url_hash,
                        published_at=ensure_utc(it["published_at"]),
                        fetched_at=utcnow(),
                        status="fetched",
                    )

                    try:
                        session.add(article)
                        session.commit()
                        inserted_articles += 1
                    except IntegrityError:
                        session.rollback()
                        skipped_dupe += 1
                        continue

                    text_body = fetch_and_extract(url)
                    if not text_body:
                        article.status = "no_text"
                        session.commit()
                        continue

                    if not _topic_match(settings.topic_keywords, article.title, text_body):
                        article.status = "filtered_out"
                        session.commit()
                        continue

                    article.clean_text = text_body
                    article.content_hash = sha256_hex(normalize_text(text_body)[:20000])
                    article.status = "ready"
                    session.commit()
                    updated_text += 1

                    chunks = chunk_text(text_body)
                    if not chunks:
                        continue

                    for idx, ch in enumerate(chunks):
                        ch_hash = sha256_hex(f"{article.id}:{idx}:{normalize_text(ch)}")
                        row = ArticleChunk(
                            article_id=article.id,
                            chunk_index=idx,
                            chunk_text=ch,
                            chunk_hash=ch_hash,
                        )
                        try:
                            session.add(row)
                            session.commit()
                        except IntegrityError:
                            session.rollback()

                    if client is None:
                        continue

                    chunk_ids = (
                        session.execute(
                            select(ArticleChunk.id, ArticleChunk.chunk_text)
                            .where(ArticleChunk.article_id == article.id)
                            .where(ArticleChunk.embedding.is_(None))
                            .order_by(ArticleChunk.chunk_index.asc())
                        )
                        .all()
                    )
                    if not chunk_ids:
                        continue

                    texts = [t for (_id, t) in chunk_ids]
                    vecs = embed_texts(client, settings.openai_embed_model, texts)

                    if not vecs:
    # No embeddings available (e.g. insufficient quota). Keep chunks without vectors.
                        vecs = [None] * len(texts)

                    for (cid, _), vec in zip(chunk_ids, vecs):
                        session.execute(
                            text("UPDATE article_chunks SET embedding = :v WHERE id = :id"),
                            {"v": vec, "id": cid},
                        )
                    session.commit()
                    embedded_chunks += len(vecs)

            return {
                "status": "ok",
                "inserted_articles": inserted_articles,
                "updated_text": updated_text,
                "embedded_chunks": embedded_chunks,
                "skipped_dupe": skipped_dupe,
            }
        finally:
            _advisory_unlock(session, lock_key)
            session.commit()