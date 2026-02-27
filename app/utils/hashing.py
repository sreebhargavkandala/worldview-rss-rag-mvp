from __future__ import annotations
import hashlib
import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

_ws = re.compile(r"\s+")

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8", errors="ignore")).hexdigest()

def normalize_text(s: str) -> str:
    return _ws.sub(" ", (s or "").strip().lower())

def canonicalize_url(url: str) -> str:
    """
    Deterministic URL canonicalisation for idempotency.
    Removes fragments, sorts query params, strips trailing slash.
    """
    u = (url or "").strip()
    parts = urlsplit(u)
    scheme = parts.scheme.lower() or "https"
    netloc = parts.netloc.lower()
    path = parts.path.rstrip("/") or "/"
    query = urlencode(sorted(parse_qsl(parts.query, keep_blank_values=True)))
    # drop fragment
    return urlunsplit((scheme, netloc, path, query, ""))