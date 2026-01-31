import os, time, uuid
import yaml
from app.project_paths import policies_dir, policies_meta_path
from app.crypto_store import load_enc_json, save_enc_json

def _load_meta(project_id: str):
    return load_enc_json(policies_meta_path(project_id), [])

def _save_meta(project_id: str, items):
    save_enc_json(policies_meta_path(project_id), items)

def list_policies(project_id: str):
    return _load_meta(project_id)

def create_policy(project_id: str, filename: str, content_bytes: bytes):
    pid=f"pol_{uuid.uuid4().hex[:10]}"
    pdir=policies_dir(project_id)
    path=os.path.join(pdir, f"{pid}__{filename}")
    with open(path,"wb") as f:
        f.write(content_bytes)
    items=_load_meta(project_id)
    items.append({"policy_id": pid, "project_id": project_id, "filename": filename, "path": path, "created_at": int(time.time())})
    _save_meta(project_id, items)
    return pid

def load_policy_yaml(project_id: str, policy_id: str):
    for p in _load_meta(project_id):
        if p.get("policy_id")==policy_id:
            with open(p["path"],"rb") as f:
                return yaml.safe_load(f.read()) or {}
    return {}

def get_policy(project_id: str, policy_id: str):
    for p in _load_meta(project_id):
        if p.get("policy_id")==policy_id:
            return p
    return None
