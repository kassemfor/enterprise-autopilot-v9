import os, json, time, uuid

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
REVIEWS_DIR = os.path.join(DATA_DIR, "reviews")
os.makedirs(REVIEWS_DIR, exist_ok=True)

def save_review(run_id: str, review: dict):
    rid = f"rev_{uuid.uuid4().hex[:10]}"
    review = dict(review or {})
    review["review_id"] = rid
    review["run_id"] = run_id
    review["created_at"] = int(time.time())
    path = os.path.join(REVIEWS_DIR, f"{run_id}__{rid}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(review, f, ensure_ascii=False, indent=2)
    return review

def list_reviews(run_id: str):
    out=[]
    if not os.path.exists(REVIEWS_DIR):
        return []
    for fn in os.listdir(REVIEWS_DIR):
        if fn.startswith(run_id+"__") and fn.endswith(".json"):
            path=os.path.join(REVIEWS_DIR, fn)
            try:
                with open(path,"r",encoding="utf-8") as f:
                    out.append(json.load(f))
            except: 
                pass
    out.sort(key=lambda x: x.get("created_at",0), reverse=True)
    return out
