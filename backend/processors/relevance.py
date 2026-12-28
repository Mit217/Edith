import re
from datetime import datetime, timedelta

KEYWORDS = {
    "Backend": ["backend", "back-end", "api", "fastapi", "django"],
    "Cloud": ["cloud", "aws", "azure", "gcp", "devops", "kubernetes"],
    "Software": ["software", "developer", "python", "java"],
    "AI/ML": ["ai", "ml", "machine learning", "deep learning", "llm"],
    "Data": ["data science", "data scientist", "data analyst"],
}
NEARBY = ["kochi", "cochin", "ernakulam", "trivandrum", "thiruvananthapuram"]
OPEN_LOCATIONS = NEARBY + ["india", "anywhere", "worldwide", "asia", "remote",
                           "bangalore", "bengaluru", "hyderabad", "pune", "chennai",
                           "mumbai", "gurgaon", "gurugram", "noida"]
SENIOR = ["senior", "sr", "staff", "principal", "lead", "manager", "director", "head",
          "intermediate", "ii", "iii", "iv", "l2", "l3", "l4",
          "architect", "engineer 3", "engineer 4", "engineer 5"]
ENTRY = ["intern", "internship", "junior", "graduate", "fresher", "trainee",
         "entry level", "entry-level"]

def has(text, words):
    return any(re.search(rf"\b{re.escape(w)}\b", text, re.I) for w in words)

def needs_experience(text):
    pattern = r"\b([1-9]\d?)\s*(?:\+|(?:-|–|to)\s*\d+)?\s*(?:years?|yrs?)(?:\s+of)?[\w\s]{0,30}?experience|experience\s*:\s*([1-9])"
    return bool(re.search(pattern, text or "", re.I))

def evaluate(item):
    """Return (score, matched interests); a score of 0 means hide."""
    posted = getattr(item, "published_at", None)
    if posted and posted < datetime.now() - timedelta(days=30):
        return 0, []
    location = item.location or ""
    if has(item.title, SENIOR) or (location and not has(location, OPEN_LOCATIONS)):
        return 0, []
    if needs_experience(item.description):
        return 0, []

    score, matches, in_title = 0, [], False
    for interest, words in KEYWORDS.items():
        title_hit = has(item.title, words)
        points = 3 * title_hit + has(item.description or "", words)
        if points:
            score += points
            matches.append(interest)
            in_title = in_title or title_hit

    entry = has(item.title, ENTRY)
    if not score or not (in_title or entry):
        return 0, []

    remote = "weworkremotely" in (item.source or "") or has(
        f"{item.title} {location}", ["remote", "anywhere", "worldwide"])
    if has(item.title, ["intern", "internship"]):
        score += 100
    elif entry:
        score += 50
    if remote:
        score += 30
    elif has(location, NEARBY):
        score += 20
    return score, matches