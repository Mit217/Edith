import sys
from pathlib import Path
import uvicorn

log = open(Path(__file__).with_name("edith.log"), "a", buffering=1, encoding="utf-8")
sys.stdout = sys.stderr = log

uvicorn.run("backend.main:app", host="127.0.0.1", port=8000)