from datetime import datetime
import feedparser
import requests
from bs4 import BeautifulSoup
from sqlalchemy import select
from backend.database.models import Opportunity

def collect_feed(db, feed_url):
    response = requests.get(feed_url, timeout=20, headers={"User-Agent": "Edith/0.1"})
    response.raise_for_status()
    new = updated = 0

    for entry in feedparser.parse(response.content).entries:
        url, title = entry.get("link"), entry.get("title")
        if not url or not title:
            continue
        company = None
        if ": " in title:  # many job feeds use "Company: Role"
            company, title = title.split(": ", 1)
        text = BeautifulSoup(entry.get("summary", ""), "html.parser").get_text(" ", strip=True)
        date = entry.get("published_parsed")

        item = db.scalar(select(Opportunity).where(Opportunity.url == url))
        if item is None:
            db.add(Opportunity(
                url=url, title=title, company=company, description=text,
                location=entry.get("region"), source=feed_url,
                published_at=datetime(*date[:6]) if date else None,
            ))
            new += 1
        elif (item.title, item.description) != (title, text):
            item.title, item.description = title, text
            updated += 1

    db.commit()
    return {"new": new, "updated": updated}