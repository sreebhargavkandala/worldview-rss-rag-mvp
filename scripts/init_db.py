from __future__ import annotations
from sqlalchemy import text
from app.config import get_settings
from app.db import make_engine
from app.models import Base

def main():
    settings = get_settings()
    engine = make_engine(settings.database_url)

    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(bind=engine)
    print("DB initialized (pgvector enabled, tables created).")

if __name__ == "__main__":
    main()