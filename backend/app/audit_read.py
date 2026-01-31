import os, json

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
AUDIT_PATH = os.path.join(DATA_DIR, "audit", "audit.jsonl")

def read_audit(limit: int = 2000):
    if not os.path.exists(AUDIT_PATH):
        return []
    out=[]
    with open(AUDIT_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line=line.strip()
            if not line: 
                continue
            try:
                out.append(json.loads(line))
            except:
                continue
    return out[-limit:]
