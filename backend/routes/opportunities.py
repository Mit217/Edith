from datetime import datetime
import requests
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session
from backend.collectors.rss import collect_feed
from backend.config import RSS_FEEDS
from backend.database.db import get_db
from backend.database.models import Opportunity
from backend.processors.relevance import evaluate
import os
from backend.database.models import Notification
from backend.collectors.workday import collect_intel
from backend.collectors.boards import collect_boards

router = APIRouter()

class OpportunityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    company: str | None
    location: str | None
    url: str
    published_at: datetime | None
    score: int = 0
    matches: list[str] = []

@router.get("/opportunities", response_model=list[OpportunityOut])
def list_opportunities(limit: int = Query(50, ge=1, le=200), db: Session = Depends(get_db)):
    results = []
    for item in db.scalars(select(Opportunity).order_by(Opportunity.collected_at.desc())):
        item.score, item.matches = evaluate(item)
        if item.score:
            results.append(item)
    return sorted(results, key=lambda i: i.score, reverse=True)[:limit]

@router.post("/collect/rss")
def collect_rss(db: Session = Depends(get_db)):
    results = {}
    for url in RSS_FEEDS:
        try:
            results[url] = collect_feed(db, url)
        except requests.RequestException as error:
            results[url] = {"error": str(error)}
        try:
            results["intel"] = collect_intel(db)
        except requests.RequestException as error:
            results["intel"] = {"error": str(error)}
    results.update(collect_boards(db))
    return results

@router.post("/notify/telegram")
def notify_telegram(db: Session = Depends(get_db)):
    token, chat_id = os.getenv("TELEGRAM_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return {"error": "Telegram settings missing in .env"}

    sent = set(db.scalars(select(Notification.opportunity_id)))
    matches = [(evaluate(i)[0], i) for i in db.scalars(select(Opportunity)) if i.id not in sent]
    matches = sorted([m for m in matches if m[0]], key=lambda m: m[0], reverse=True)[:10]
    if not matches:
        return {"sent": 0}

    text = "Edith: new matches\n\n" + "\n\n".join(
        f"{i.title} ({i.company or 'Unknown'})\n{i.url}" for _, i in matches
    )
    try:
        response = requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                                 json={"chat_id": chat_id, "text": text}, timeout=20)
    except requests.RequestException:
        return {"error": "Could not reach Telegram"}
    if not response.ok:
        return {"error": f"Telegram returned {response.status_code}"}

    db.add_all([Notification(opportunity_id=i.id) for _, i in matches])
    db.commit()
    return {"sent": len(matches)}