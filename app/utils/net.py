from __future__ import annotations
import requests

UA = "worldview-mvp/1.0"

def get(url: str, timeout: int = 20) -> requests.Response:
    return requests.get(url, timeout=timeout, headers={"User-Agent": UA})