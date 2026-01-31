import os, json, time

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
AUDIT_DIR = os.path.join(DATA_DIR, "audit")
os.makedirs(AUDIT_DIR, exist_ok=True)
AUDIT_PATH = os.path.join(AUDIT_DIR, "audit.jsonl")

def log(action: str, user: dict | None=None, run_id: str | None=None, details: dict | None=None):
    rec = {"ts": int(time.time()), "action": action, "user": user or {}, "run_id": run_id, "details": details or {}}
    with open(AUDIT_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
