from __future__ import annotations
import datetime as dt

UTC = dt.timezone.utc

def utcnow() -> dt.datetime:
    return dt.datetime.now(tz=UTC)

def ensure_utc(d: dt.datetime) -> dt.datetime:
    if d.tzinfo is None:
        return d.replace(tzinfo=UTC)
    return d.astimezone(UTC)