import os, time, uuid
from app.parsers import extract_text, extract_docx_outline, discover_placeholders_docx
from app.project_paths import templates_dir, templates_meta_path
from app.crypto_store import load_enc_json, save_enc_json

def _load_meta(project_id: str):
    return load_enc_json(templates_meta_path(project_id), [])

def _save_meta(project_id: str, items):
    save_enc_json(templates_meta_path(project_id), items)

def list_templates(project_id: str):
    return _load_meta(project_id)

def get_template(project_id: str, template_id: str):
    for t in _load_meta(project_id):
        if t["template_id"] == template_id:
            return t
    return None

def create_template(project_id: str, filename: str, content_bytes: bytes, doc_type: str="GENERIC",
                    required_sections=None, required_diagrams=None):
    template_id = f"tpl_{uuid.uuid4().hex[:10]}"
    tdir = templates_dir(project_id)
    path = os.path.join(tdir, f"{template_id}__{filename}")
    with open(path, "wb") as f:
        f.write(content_bytes)

    parsed_text = extract_text(filename, content_bytes)
    outline=[]
    placeholders={"text_placeholders": [], "diagram_placeholders": []}
    if filename.lower().endswith(".docx"):
        try: outline = extract_docx_outline(content_bytes)
        except: outline=[]
        try: placeholders = discover_placeholders_docx(content_bytes)
        except: placeholders={"text_placeholders": [], "diagram_placeholders": []}

    meta=_load_meta(project_id)
    meta.append({
        "template_id": template_id,
        "project_id": project_id,
        "filename": filename,
        "path": path,
        "doc_type": doc_type,
        "required_sections": required_sections or [],
        "required_diagrams": required_diagrams or [],
        "outline": outline,
        "placeholders": placeholders,
        "parsed_preview": (parsed_text[:1000] if isinstance(parsed_text,str) else ""),
        "created_at": int(time.time())
    })
    _save_meta(project_id, meta)
    return template_id

def read_template_bytes(project_id: str, template_id: str) -> bytes:
    t = get_template(project_id, template_id)
    if not t: return b""
    with open(t["path"], "rb") as f:
        return f.read()

def read_template_text(project_id: str, template_id: str) -> str:
    t = get_template(project_id, template_id)
    if not t: return ""
    with open(t["path"], "rb") as f:
        content=f.read()
    return extract_text(t["filename"], content)
