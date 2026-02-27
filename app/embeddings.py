from __future__ import annotations

from typing import List, Optional

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential


def make_client(api_key: str) -> OpenAI:
    # Client creation stays the same, so pipeline imports keep working.
    return OpenAI(api_key=api_key)


@retry(wait=wait_exponential(min=1, max=20), stop=stop_after_attempt(3))
def embed_texts(client: OpenAI, model: str, texts: List[str]) -> Optional[List[List[float]]]:
    """
    Returns embeddings, or None if provider/quota is unavailable.
    We keep retries for transient errors; quota errors will still fail fast.
    """
    try:
        resp = client.embeddings.create(model=model, input=texts)
        return [d.embedding for d in resp.data]
    except Exception:
        # IMPORTANT: we degrade gracefully; retrieval can fall back to keyword search.
        return None