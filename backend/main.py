from contextlib import asynccontextmanager
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI
from backend.database import models  # registers the tables
from backend.database.db import Base, SessionLocal, engine
from backend.routes.opportunities import router, collect_rss, notify_telegram

def run_cycle():
    with SessionLocal() as db:
        print("Collected:", collect_rss(db))
        print("Notified:", notify_telegram(db))

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    scheduler = BackgroundScheduler()
    scheduler.add_job(run_cycle, "interval", hours=6, next_run_time=datetime.now())
    scheduler.start()
    yield
    scheduler.shutdown()

app = FastAPI(title="Edith", lifespan=lifespan)
app.include_router(router)

@app.get("/")
def root():
    return {"app": "Edith"}

@app.get("/health")
def health():
    return {"status": "ok"}