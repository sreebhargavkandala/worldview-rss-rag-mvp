from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

def make_engine(database_url: str):
    # pool_pre_ping avoids stale connections
    return create_engine(database_url, pool_pre_ping=True)

def make_session_factory(engine):
    return sessionmaker(bind=engine, autoflush=False, autocommit=False)