import os
import requests
from sqlalchemy import select
from backend.database.models import Opportunity
from backend.processors.relevance import ENTRY, has

def names(key):
    return [n.strip() for n in os.getenv(key, "").split(",") if n.strip()]

def fetch(url):
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()

def save(db, company, jobs):
    new = 0
    for title, url, location in jobs:
        if not has(title, ENTRY) or db.scalar(select(Opportunity).where(Opportunity.url == url)):
            continue
        db.add(Opportunity(title=title, url=url, location=location, company=company,
                           description="", source="careers"))
        new += 1
    db.commit()
    return {"new": new}

def collect_boards(db):
    results = {}
    for name in names("GREENHOUSE_BOARDS"):
        try:
            data = fetch(f"https://boards-api.greenhouse.io/v1/boards/{name}/jobs")
            results[name] = save(db, name, [
                (j["title"], j["absolute_url"], j["location"]["name"]) for j in data["jobs"]])
        except requests.RequestException as error:
            results[name] = {"error": str(error)}
    for name in names("LEVER_BOARDS"):
        try:
            data = fetch(f"https://api.lever.co/v0/postings/{name}?mode=json")
            results[name] = save(db, name, [
                (j["text"], j["hostedUrl"], j["categories"].get("location")) for j in data])
        except requests.RequestException as error:
            results[name] = {"error": str(error)}
    return results