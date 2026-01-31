import os, time, uuid
import yaml
from app.project_paths import rubrics_dir, rubrics_meta_path
from app.crypto_store import load_enc_json, save_enc_json

def _load_meta(project_id: str):
    return load_enc_json(rubrics_meta_path(project_id), [])

def _save_meta(project_id: str, items):
    save_enc_json(rubrics_meta_path(project_id), items)

def list_rubrics(project_id: str):
    return _load_meta(project_id)

def create_rubric(project_id: str, filename: str, content_bytes: bytes):
    rid = f"rb_{uuid.uuid4().hex[:10]}"
    rdir=rubrics_dir(project_id)
    path = os.path.join(rdir, f"{rid}__{filename}")
    with open(path, "wb") as f:
        f.write(content_bytes)
    meta=_load_meta(project_id)
    meta.append({"rubric_id": rid, "project_id": project_id, "filename": filename, "path": path, "created_at": int(time.time())})
    _save_meta(project_id, meta)
    return rid

def load_rubric_yaml(project_id: str, rubric_id: str):
    for r in _load_meta(project_id):
        if r["rubric_id"] == rubric_id:
            with open(r["path"], "rb") as f:
                return yaml.safe_load(f.read()) or {}
    return {}

def get_rubric(project_id: str, rubric_id: str):
    for r in _load_meta(project_id):
        if r["rubric_id"] == rubric_id:
            return r
    return None
