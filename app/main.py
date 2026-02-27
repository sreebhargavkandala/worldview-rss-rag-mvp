from __future__ import annotations

from fastapi import FastAPI
from apscheduler.schedulers.background import BackgroundScheduler

from .config import get_settings
from .ingest.pipeline import run_ingestion
from .rag.brief import generate_red_sea_brief

app = FastAPI(title="Worldview RSS + RAG MVP")
scheduler = BackgroundScheduler()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ingest/run")
def ingest_run():
    settings = get_settings()
    return run_ingestion(settings)

@app.get("/brief/red-sea")
def brief_red_sea():
    settings = get_settings()
    return generate_red_sea_brief(settings)

@app.on_event("startup")
def _startup():
    settings = get_settings()
    scheduler.add_job(lambda: run_ingestion(settings), "interval", minutes=settings.ingest_interval_minutes, id="ingest")
    scheduler.start()

@app.on_event("shutdown")
def _shutdown():
    scheduler.shutdown(wait=False)