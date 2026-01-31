import os, json, time, uuid

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
ORGS_DIR = os.path.join(DATA_DIR, "orgs")
os.makedirs(ORGS_DIR, exist_ok=True)

ORGS_PATH = os.path.join(ORGS_DIR, "orgs.json")
PROJECTS_PATH = os.path.join(ORGS_DIR, "projects.json")
MEMBERSHIPS_PATH = os.path.join(ORGS_DIR, "memberships.json")  # user->project roles

def _load(path, default):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def _save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)

def list_orgs():
    return _load(ORGS_PATH, [])

def create_org(name: str):
    orgs=list_orgs()
    oid=f"org_{uuid.uuid4().hex[:10]}"
    org={"org_id": oid, "name": name, "created_at": int(time.time())}
    orgs.append(org)
    _save(ORGS_PATH, orgs)
    return org

def list_projects(org_id: str | None=None):
    projs=_load(PROJECTS_PATH, [])
    if org_id:
        projs=[p for p in projs if p.get("org_id")==org_id]
    return projs

def create_project(org_id: str, name: str):
    projs=_load(PROJECTS_PATH, [])
    pid=f"prj_{uuid.uuid4().hex[:10]}"
    prj={"project_id": pid, "org_id": org_id, "name": name, "created_at": int(time.time())}
    projs.append(prj)
    _save(PROJECTS_PATH, projs)
    return prj

def get_project(project_id: str):
    for p in _load(PROJECTS_PATH, []):
        if p.get("project_id")==project_id:
            return p
    return None

def _memberships():
    return _load(MEMBERSHIPS_PATH, [])

def set_membership(username: str, project_id: str, role: str):
    items=_memberships()
    items=[m for m in items if not (m.get("username")==username and m.get("project_id")==project_id)]
    items.append({"username": username, "project_id": project_id, "role": role, "updated_at": int(time.time())})
    _save(MEMBERSHIPS_PATH, items)
    return True

def list_memberships(project_id: str | None=None, username: str | None=None):
    items=_memberships()
    if project_id:
        items=[m for m in items if m.get("project_id")==project_id]
    if username:
        items=[m for m in items if m.get("username")==username]
    return items

def get_user_role(username: str, project_id: str):
    for m in _memberships():
        if m.get("username")==username and m.get("project_id")==project_id:
            return m.get("role")
    return None
