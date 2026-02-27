from __future__ import annotations

import trafilatura
from ..utils.net import get
from ..utils.text import clean_text_basic

def fetch_and_extract(url: str) -> str | None:
    try:
        r = get(url, timeout=25)
        if r.status_code >= 400:
            return None
        html = r.text
        extracted = trafilatura.extract(html, include_comments=False, include_tables=False)
        if not extracted:
            return None
        return clean_text_basic(extracted)
    except Exception:
        return None