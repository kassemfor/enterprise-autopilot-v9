import os, json
from fastapi import FastAPI, UploadFile, Form, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from app.rag import rag_add
from app.generate import generate
from app.runs import load_run, run_dir
from app.diagram_embed import embed_into_docx_file
from app.reviews import save_review, list_reviews
from app.run_tools import list_runs, diff_runs
from app.auth import ensure_default_users, authenticate, create_token, get_current_user, require_role
from app.audit import log as audit_log
from app.publish import publish_run
from app.orgs import create_org, list_orgs, create_project, list_projects, set_membership, list_memberships
from app.project_rbac import require_project_role
from app.policies import create_policy, list_policies
from app.rubrics import create_rubric, list_rubrics, load_rubric_yaml
from app.templates_store import create_template, list_templates, get_template
from app.template_packs import create_pack, list_packs
from app.audit_read import read_audit
from app.bootstrap import seed_project

ensure_default_users()

app = FastAPI(title="Enterprise Autopilot V9")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
def health(): return {"ok": True}

# Auth
@app.post("/auth/login")
def login(username: str = Form(...), password: str = Form(...)):
    u = authenticate(username, password)
    if not u:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    tok = create_token(u)
    audit_log("auth.login", user=u)
    return {"access_token": tok, "token_type":"bearer", "user": u}

@app.get("/auth/me")
def me(user=Depends(get_current_user)):
    return user

# Admin org/project/membership
@app.get("/orgs")
def orgs(user=Depends(get_current_user)):
    return list_orgs()

@app.post("/orgs/create")
def orgs_create(name: str = Form(...), user=Depends(require_role("admin"))):
    o=create_org(name)
    audit_log("org.create", user=user, details=o)
    return o

@app.get("/projects")
def projects(org_id: str = "", user=Depends(get_current_user)):
    return list_projects(org_id=org_id or None)

@app.post("/projects/create")
def projects_create(org_id: str = Form(...), name: str = Form(...), user=Depends(require_role("admin"))):
    p=create_project(org_id, name)
    audit_log("project.create", user=user, details=p)
    return p

@app.post("/projects/membership")
def membership(username: str = Form(...), project_id: str = Form(...), role: str = Form(...), user=Depends(require_role("admin"))):
    ok=set_membership(username, project_id, role)
    audit_log("project.membership.set", user=user, details={"username": username, "project_id": project_id, "role": role})
    return {"ok": ok}

@app.get("/projects/memberships")
def memberships(project_id: str="", username: str="", user=Depends(require_role("admin"))):
    return list_memberships(project_id=project_id or None, username=username or None)

# Bootstrap wizard endpoint (project_admin)
@app.post("/projects/{project_id}/bootstrap")
def bootstrap(project_id: str, ctx=Depends(require_project_role("project_admin"))):
    res = seed_project(project_id)
    audit_log("project.bootstrap", user=ctx["user"], details={"project_id": project_id, **res})
    return res

# Templates/Packs (project scoped)
@app.get("/templates")
def templates(ctx=Depends(require_project_role("project_viewer"))):
    return list_templates(ctx["project_id"])

@app.get("/template-packs")
def packs(ctx=Depends(require_project_role("project_viewer"))):
    return list_packs(ctx["project_id"])

@app.post("/template-packs/create")
async def packs_create(name: str = Form(...), template_ids: str = Form(...), ctx=Depends(require_project_role("project_author"))):
    tids=[t.strip() for t in template_ids.split(",") if t.strip()]
    pid=create_pack(ctx["project_id"], name=name, template_ids=tids)
    audit_log("template_pack.create", user=ctx["user"], details={"project_id": ctx["project_id"], "pack_id": pid, "template_ids": tids})
    return {"pack_id": pid}

@app.get("/templates/{template_id}/placeholders")
def template_placeholders(template_id: str, ctx=Depends(require_project_role("project_viewer"))):
    t=get_template(ctx["project_id"], template_id)
    if not t: return {"error":"not found"}
    return t.get("placeholders") or {"text_placeholders": [], "diagram_placeholders": []}

@app.post("/templates/upload")
async def upload_template(file: UploadFile, doc_type: str = Form("GENERIC"), required_sections: str = Form(""), required_diagrams: str = Form(""),
                         ctx=Depends(require_project_role("project_author"))):
    content = await file.read()
    sections=[s.strip() for s in required_sections.split(",") if s.strip()]
    diagrams=[s.strip() for s in required_diagrams.split(",") if s.strip()]
    template_id = create_template(ctx["project_id"], file.filename, content, doc_type=doc_type, required_sections=sections, required_diagrams=diagrams)
    rag_add([f"[TEMPLATE]\n{doc_type}\n{file.filename}"])
    audit_log("template.upload", user=ctx["user"], details={"project_id": ctx["project_id"], "template_id": template_id, "filename": file.filename, "doc_type": doc_type})
    return {"template_id": template_id}

# Rubrics (project scoped)
@app.get("/rubrics")
def rubrics(ctx=Depends(require_project_role("project_viewer"))):
    return list_rubrics(ctx["project_id"])

@app.post("/rubrics/upload")
async def upload_rubric(file: UploadFile, ctx=Depends(require_project_role("project_author"))):
    b = await file.read()
    rid = create_rubric(ctx["project_id"], file.filename, b)
    try:
        y = load_rubric_yaml(ctx["project_id"], rid)
        rag_add([f"[RUBRIC]\n{y.get('rubric_name','Rubric')}\n{y}"])
    except Exception:
        pass
    audit_log("rubric.upload", user=ctx["user"], details={"project_id": ctx["project_id"], "rubric_id": rid, "filename": file.filename})
    return {"rubric_id": rid}

# Policies (project scoped)
@app.get("/policies")
def policies(ctx=Depends(require_project_role("project_viewer"))):
    return list_policies(ctx["project_id"])

@app.post("/policies/upload")
async def policies_upload(file: UploadFile, ctx=Depends(require_project_role("project_author"))):
    b=await file.read()
    pid=create_policy(ctx["project_id"], file.filename, b)
    audit_log("policy.upload", user=ctx["user"], details={"project_id": ctx["project_id"], "policy_id": pid, "filename": file.filename})
    return {"policy_id": pid}

# Generate
@app.post("/generate")
async def generate_endpoint(
    goal: str = Form(...),
    template_ids: str = Form(""),
    pack_id: str = Form(""),
    rubric_id: str = Form(""),
    render_docx: bool = Form(True),
    map_to_template: bool = Form(True),
    placeholder_fill: bool = Form(True),
    run_consistency: bool = Form(True),
    auto_fix: bool = Form(False),
    run_scoring: bool = Form(True),
    docs: UploadFile | None = None,
    ctx=Depends(require_project_role("project_reviewer"))
):
    tids=[]
    if pack_id:
        for p in list_packs(ctx["project_id"]):
            if p["pack_id"] == pack_id:
                tids = p["template_ids"]; break
    if not tids:
        tids=[t.strip() for t in (template_ids or "").split(",") if t.strip()]

    docs_bytes=None; docs_name=None
    if docs is not None:
        docs_bytes = await docs.read(); docs_name = docs.filename

    out = generate(
        goal=goal, template_ids=tids, docs_filename=docs_name, docs_bytes=docs_bytes,
        project_id=ctx["project_id"],
        render_docx_flag=bool(render_docx), map_to_template=bool(map_to_template), placeholder_fill=bool(placeholder_fill),
        run_consistency=bool(run_consistency), auto_fix_enabled=bool(auto_fix),
        rubric_id=rubric_id or "", run_scoring=bool(run_scoring)
    )
    audit_log("run.generate", user=ctx["user"], run_id=out.get("run_id"), details={"project_id": ctx["project_id"], "rubric_id": rubric_id, "templates": tids, "pack_id": pack_id})
    return out

# Runs/Diff
@app.get("/runs")
def runs_list(ctx=Depends(require_project_role("project_viewer"))):
    runs_dir = os.getenv("RUNS_DIR","./data/runs")
    items=list_runs(runs_dir)
    pid=ctx["project_id"]
    filtered=[]
    for r in items:
        rr=load_run(r["run_id"]) or {}
        if rr.get("project_id")==pid:
            filtered.append(r)
    return filtered

@app.get("/runs/{run_id}")
def get_run(run_id: str, ctx=Depends(require_project_role("project_viewer"))):
    r=load_run(run_id)
    if not r: return {"error":"not found"}
    if r.get("project_id") != ctx["project_id"] and ctx["user"].get("role")!="admin":
        raise HTTPException(status_code=403, detail="Run not in this project")
    return r

@app.get("/runs/{run_id}/diff/{other_run_id}")
def diff(run_id: str, other_run_id: str, ctx=Depends(require_project_role("project_viewer"))):
    a = load_run(run_id) or {}
    b = load_run(other_run_id) or {}
    if not a or not b:
        return {"error":"run not found"}
    if a.get("project_id")!=ctx["project_id"] or b.get("project_id")!=ctx["project_id"]:
        raise HTTPException(status_code=403, detail="Runs must be in selected project")
    return {"run_a": run_id, "run_b": other_run_id, "diffs": diff_runs(a,b)}

@app.get("/runs/{run_id}/file/{filename}")
def get_run_file(run_id: str, filename: str, token: str = None, ctx=Depends(require_project_role("project_viewer", allow_query_token=True))):
    r=load_run(run_id) or {}
    if r.get("project_id")!=ctx["project_id"] and ctx["user"].get("role")!="admin":
        raise HTTPException(status_code=403, detail="Run not in this project")
    path=os.path.join(run_dir(run_id), filename)
    if not os.path.exists(path): return {"error":"file not found"}
    return FileResponse(path, filename=filename)

# Reviews
@app.get("/runs/{run_id}/reviews")
def get_reviews(run_id: str, ctx=Depends(require_project_role("project_viewer"))):
    r=load_run(run_id) or {}
    if r.get("project_id")!=ctx["project_id"]:
        raise HTTPException(status_code=403, detail="Run not in this project")
    return list_reviews(run_id)

@app.post("/runs/{run_id}/reviews/submit")
async def submit_review(run_id: str, decision: str = Form(...), comments: str = Form(""), structured: str = Form(""),
                        ctx=Depends(require_project_role("project_reviewer"))):
    r=load_run(run_id) or {}
    if r.get("project_id")!=ctx["project_id"]:
        raise HTTPException(status_code=403, detail="Run not in this project")
    payload = {"decision": decision, "comments": comments}
    if structured:
        try:
            payload["structured"] = json.loads(structured)
        except Exception:
            payload["structured_raw"] = structured
    review = save_review(run_id, payload)
    audit_log("review.submit", user=ctx["user"], run_id=run_id, details={"project_id": ctx["project_id"], "decision": decision})
    return review

# Publish
@app.post("/runs/{run_id}/publish")
def publish(run_id: str, policy_id: str = Form(""), ctx=Depends(require_project_role("project_admin"))):
    signing_key = os.getenv("SIGNING_KEY","dev_signing_key_change_me")
    res = publish_run(run_id, signing_key, policy_id=policy_id or "")
    audit_log("run.publish", user=ctx["user"], run_id=run_id, details={"project_id": ctx["project_id"], "ok": bool(res.get("ok")), "reasons": res.get("reasons"), "policy_id": policy_id})
    return res

# Audit viewer
@app.get("/audit")
def audit(limit: int = 500, ctx=Depends(require_project_role("project_admin"))):
    events = read_audit(limit=5000)
    pid = ctx["project_id"]
    filt=[]
    for e in events:
        d=e.get("details") or {}
        if d.get("project_id")==pid or e.get("action","").startswith("auth."):
            filt.append(e)
    return filt[-limit:]

# Diagrams embed
@app.post("/runs/{run_id}/embed-diagrams")
async def embed_diagrams_ep(run_id: str, docx_filename: str = Form(...), keys: str = Form(...), files: list[UploadFile] = Form(...),
                            ctx=Depends(require_project_role("project_author"))):
    r=load_run(run_id) or {}
    if r.get("project_id")!=ctx["project_id"]:
        raise HTTPException(status_code=403, detail="Run not in this project")
    key_list=[k.strip() for k in keys.split(",") if k.strip()]
    diagrams={}
    for i, uf in enumerate(files):
        b = await uf.read()
        k = key_list[i] if i < len(key_list) else (uf.filename or f"diagram_{i}")
        diagrams[k]=b
    path=os.path.join(run_dir(run_id), docx_filename)
    if not os.path.exists(path): return {"error":"docx not found"}
    embed_into_docx_file(path, diagrams)
    audit_log("run.embed_diagrams", user=ctx["user"], run_id=run_id, details={"project_id": ctx["project_id"], "docx": docx_filename, "keys": key_list})
    return {"ok": True, "docx": f"/runs/{run_id}/file/{docx_filename}"}
