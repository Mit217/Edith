import re

KEYWORDS = {
    "Backend": ["backend", "back-end", "api", "fastapi", "django"],
    "Cloud": ["cloud", "aws", "azure", "gcp", "devops", "kubernetes"],
    "Software": ["software", "python", "java"],
    "AI/ML": ["ai", "ml", "machine learning", "deep learning", "llm"],
    "Data": ["data science", "data scientist", "data analyst"],
}
OPEN_LOCATIONS = ["india", "anywhere", "worldwide", "asia"]
SENIOR = ["senior", "sr", "staff", "principal", "lead", "manager", "director",
          "intermediate", "ii", "iii", "iv", "l2", "l3", "l4"]
ENTRY = ["intern", "internship", "junior", "graduate", "fresher", "trainee", "entry level", "entry-level"]

def has(text, words):
    return any(re.search(rf"\b{re.escape(w)}\b", text, re.I) for w in words)

def evaluate(item):
    """Return (score, matched interests); a score of 0 means hide."""
    location = item.location or ""  # unknown locations are kept
    if has(item.title, SENIOR) or (location and not has(location, OPEN_LOCATIONS)):
        return 0, []
    score, matches = 0, []
    for interest, words in KEYWORDS.items():
        points = 3 * has(item.title, words) + has(item.description, words)
        if points:
            score += points
            matches.append(interest)
        if score and has(item.title, ENTRY):
            score += 20  # show internships and entry-level roles first
        return score, matches
