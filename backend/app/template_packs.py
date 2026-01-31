import time, uuid
from app.project_paths import packs_path
from app.crypto_store import load_enc_json, save_enc_json

def _load(project_id: str):
    return load_enc_json(packs_path(project_id), [])

def _save(project_id: str, items):
    save_enc_json(packs_path(project_id), items)

def list_packs(project_id: str):
    return _load(project_id)

def create_pack(project_id: str, name: str, template_ids: list[str]):
    pid = f"pack_{uuid.uuid4().hex[:10]}"
    items=_load(project_id)
    items.append({"pack_id": pid, "project_id": project_id, "name": name or pid, "template_ids": template_ids, "created_at": int(time.time())})
    _save(project_id, items)
    return pid
