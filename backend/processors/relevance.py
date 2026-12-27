import re
from datetime import datetime, timedelta

KEYWORDS = {
    "Backend": ["backend", "back-end", "api", "fastapi", "django"],
    "Cloud": ["cloud", "aws", "azure", "gcp", "devops", "kubernetes"],
    "Software": ["software", "developer", "python", "java"],
    "AI/ML": ["ai", "ml", "machine learning", "deep learning", "llm"],
    "Data": ["data science", "data scientist", "data analyst"],
}
OPEN_LOCATIONS = ["india", "anywhere", "worldwide", "asia", "bangalore", "bengaluru",
                  "hyderabad", "pune", "chennai", "kochi", "trivandrum",
                  "thiruvananthapuram", "mumbai", "gurgaon", "gurugram", "noida"]
OPEN_LOCATIONS += ["cochin", "ernakulam"]
SENIOR = ["senior", "sr", "staff", "principal", "lead", "manager", "director", "head",
          "intermediate", "ii", "iii", "iv", "l2", "l3", "l4"]
ENTRY = ["intern", "internship", "junior", "graduate", "fresher", "trainee",
         "entry level", "entry-level"]

def has(text, words):
    return any(re.search(rf"\b{re.escape(w)}\b", text, re.I) for w in words)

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
        points = 3 * title_hit + has(item.description, words)
        if points:
            score += points
            matches.append(interest)
            in_title = in_title or title_hit

    entry = has(item.title, ENTRY)
    if not in_title and not entry:  # the title must be relevant or entry-level
        return 0, []
    if score:
        remote = "weworkremotely" in (getattr(item, "source", "") or "") or has(
            f"{item.title} {location}", ["remote", "anywhere", "worldwide"])
        if has(item.title, ["intern", "internship"]):
            score += 100
        elif entry:
            score += 50
        if remote:
            score += 30
        elif has(location, ["kochi", "cochin", "ernakulam", "trivandrum",
                            "thiruvananthapuram"]):
            score += 20    
        return score, matches

def needs_experience(text):
    pattern = r"\b([1-9]\d?)\s*(?:\+|(?:-|–|to)\s*\d+)?\s*(?:years?|yrs?)(?:\s+of)?[\w\s]{0,30}?experience|experience\s*:\s*([1-9])"
    return bool(re.search(pattern, text or "", re.I))