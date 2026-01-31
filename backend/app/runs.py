import os, json
RUNS_DIR = os.getenv("RUNS_DIR","./data/runs")
os.makedirs(RUNS_DIR, exist_ok=True)

def save_run(run_id: str, payload: dict):
    path=os.path.join(RUNS_DIR, f"{run_id}.json")
    with open(path,"w",encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return path

def load_run(run_id: str):
    path=os.path.join(RUNS_DIR, f"{run_id}.json")
    if not os.path.exists(path): return None
    with open(path,"r",encoding="utf-8") as f:
        return json.load(f)

def run_dir(run_id: str):
    d=os.path.join(RUNS_DIR, run_id)
    os.makedirs(d, exist_ok=True)
    return d
