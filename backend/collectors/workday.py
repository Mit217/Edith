import requests
from sqlalchemy import select
from backend.database.models import Opportunity

SITE = "https://intel.wd1.myworkdayjobs.com"

def collect_intel(db):
    response = requests.post(
        f"{SITE}/wday/cxs/intel/External/jobs",
        json={"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": "intern India"},
        timeout=20,
    )
    response.raise_for_status()
    new = 0
    for job in response.json().get("jobPostings", []):
        title, path = job.get("title", ""), job.get("externalPath")
        place = job.get("locationsText", "")
        if not path or "intern" not in title.lower():
            continue
        if "India" not in place and "Locations" not in place:
            continue
        url = f"{SITE}/External{path}"
        if db.scalar(select(Opportunity).where(Opportunity.url == url)):
            continue
        db.add(Opportunity(url=url, title=title, company="Intel", description="",
                           location="India" if "India" in place else None, source="intel"))
        new += 1
    db.commit()
    return {"new": new}