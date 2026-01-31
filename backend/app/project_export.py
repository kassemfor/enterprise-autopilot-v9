import os, json, zipfile, base64, time
from app.templates_store import list_templates, read_template_bytes
from app.rubrics import list_rubrics
from app.policies import list_policies
from app.template_packs import list_packs

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
EXPORT_DIR = os.path.join(DATA_DIR, "orgs", "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

def export_project(project_id: str) -> str:
    ts=int(time.time())
    out_path=os.path.join(EXPORT_DIR, f"{project_id}__export__{ts}.zip")

    payload={"project_id": project_id, "exported_at": ts, "templates": [], "rubrics": [], "policies": [], "packs": []}

    for t in list_templates(project_id=project_id):
        b=read_template_bytes(t["template_id"])
        payload["templates"].append({
            "meta": {k:v for k,v in t.items() if k!="path"},
            "content_b64": base64.b64encode(b).decode("utf-8")
        })

    for r in list_rubrics(project_id=project_id):
        rb=open(r["path"],"rb").read()
        payload["rubrics"].append({
            "meta": {k:v for k,v in r.items() if k!="path"},
            "content_b64": base64.b64encode(rb).decode("utf-8")
        })

    for p in list_policies(project_id=project_id):
        pb=open(p["path"],"rb").read()
        payload["policies"].append({
            "meta": {k:v for k,v in p.items() if k!="path"},
            "content_b64": base64.b64encode(pb).decode("utf-8")
        })

    for pack in list_packs(project_id=project_id):
        payload["packs"].append(pack)

    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("project_export.json", json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"))
    return out_path

def import_project(project_id: str, zip_bytes: bytes, templates_dir: str, rubrics_dir: str, policies_dir: str,
                   templates_meta_path: str, rubrics_meta_path: str, policies_meta_path: str, packs_path: str):
    # Load existing meta files (or defaults)
    def load_json(path, default):
        if not os.path.exists(path): return default
        with open(path,"r",encoding="utf-8") as f: return json.load(f)
    def save_json(path, obj):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path,"w",encoding="utf-8") as f: json.dump(obj,f,ensure_ascii=False,indent=2)

    templates_meta=load_json(templates_meta_path, [])
    rubrics_meta=load_json(rubrics_meta_path, [])
    policies_meta=load_json(policies_meta_path, [])
    packs_meta=load_json(packs_path, [])

    with zipfile.ZipFile(__import__("io").BytesIO(zip_bytes), "r") as z:
        data=json.loads(z.read("project_export.json").decode("utf-8"))

    # Templates
    for item in data.get("templates",[]):
        meta=item.get("meta") or {}
        b=base64.b64decode(item.get("content_b64","") or "")
        tpl_id=meta.get("template_id")
        filename=meta.get("filename","template.docx")
        # write file under new id to avoid collisions
        new_id=f"tpl_{__import__('uuid').uuid4().hex[:10]}"
        path=os.path.join(templates_dir, f"{new_id}__{filename}")
        with open(path,"wb") as f: f.write(b)
        meta["template_id"]=new_id
        meta["project_id"]=project_id
        meta["path"]=path
        templates_meta.append(meta)

    # Rubrics
    for item in data.get("rubrics",[]):
        meta=item.get("meta") or {}
        b=base64.b64decode(item.get("content_b64","") or "")
        rid=f"rb_{__import__('uuid').uuid4().hex[:10]}"
        filename=meta.get("filename","rubric.yaml")
        path=os.path.join(rubrics_dir, f"{rid}__{filename}")
        with open(path,"wb") as f: f.write(b)
        rubrics_meta.append({"rubric_id": rid, "project_id": project_id, "filename": filename, "path": path, "created_at": int(time.time())})

    # Policies (policies module already has meta file; keep compatible)
    for item in data.get("policies",[]):
        meta=item.get("meta") or {}
        b=base64.b64decode(item.get("content_b64","") or "")
        pol_id=f"pol_{__import__('uuid').uuid4().hex[:10]}"
        filename=meta.get("filename","policy.yaml")
        path=os.path.join(policies_dir, f"{pol_id}__{filename}")
        with open(path,"wb") as f: f.write(b)
        policies_meta.append({"policy_id": pol_id, "project_id": project_id, "filename": filename, "path": path, "created_at": int(time.time())})

    # Packs (re-map template ids? keep as-is but only include ones imported; simplest: skip packs)
    # We'll import packs but remove template ids that don't exist in this import
    imported_tpl_ids=set([t.get("template_id") for t in templates_meta if t.get("project_id")==project_id])
    for pack in data.get("packs",[]):
        pid=f"pack_{__import__('uuid').uuid4().hex[:10]}"
        tids=[t for t in (pack.get("template_ids") or []) if t in imported_tpl_ids]
        packs_meta.append({"pack_id": pid, "project_id": project_id, "name": pack.get("name",pid), "template_ids": tids, "created_at": int(time.time())})

    save_json(templates_meta_path, templates_meta)
    save_json(rubrics_meta_path, rubrics_meta)
    save_json(policies_meta_path, policies_meta)
    save_json(packs_path, packs_meta)

    return {"ok": True, "imported": {"templates": len(data.get("templates",[])), "rubrics": len(data.get("rubrics",[])), "policies": len(data.get("policies",[])), "packs": len(data.get("packs",[]))}}
