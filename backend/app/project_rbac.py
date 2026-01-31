from fastapi import Depends, Header, HTTPException, Query, Request
from app.auth import get_current_user, decode_token
from app.orgs import get_project, get_user_role

# project roles (project-scoped)
ROLE_ORDER = {
    "project_viewer": 1,
    "project_author": 2,
    "project_reviewer": 3,
    "project_admin": 4,
}

def get_project_ctx(x_project_id: str | None = Header(default=None, alias="X-Project-Id"),
                    user=Depends(get_current_user)):
    if not x_project_id:
        raise HTTPException(status_code=400, detail="Missing X-Project-Id header")
    prj = get_project(x_project_id)
    if not prj:
        raise HTTPException(status_code=404, detail="Project not found")
    role = get_user_role(user["username"], x_project_id)
    return {"project": prj, "project_id": x_project_id, "project_role": role, "user": user}

def get_project_ctx_with_query_token(request: Request, 
                                      x_project_id: str | None = Header(default=None, alias="X-Project-Id"),
                                      token: str = Query(default=None)):
    """Alternative context getter that accepts token via query param for file downloads"""
    # Try to get user from query token
    if token:
        try:
            data = decode_token(token)
            user = {"username": data.get("sub"), "role": data.get("role")}
        except:
            raise HTTPException(status_code=401, detail="Invalid token")
    else:
        raise HTTPException(status_code=401, detail="Missing token (use ?token=YOUR_TOKEN)")
    
    # Get project_id from header or query
    project_id = x_project_id or request.query_params.get("project_id")
    if not project_id:
        raise HTTPException(status_code=400, detail="Missing project ID")
    
    prj = get_project(project_id)
    if not prj:
        raise HTTPException(status_code=404, detail="Project not found")
    role = get_user_role(user["username"], project_id)
    return {"project": prj, "project_id": project_id, "project_role": role, "user": user}

def require_project_role(min_role: str, allow_query_token: bool = False):
    if allow_query_token:
        def _dep(ctx=Depends(get_project_ctx_with_query_token)):
            user=ctx["user"]
            if user.get("role")=="admin":
                return ctx
            role=ctx.get("project_role")
            if not role:
                raise HTTPException(status_code=403, detail="Not a member of this project")
            if ROLE_ORDER.get(role,0) < ROLE_ORDER.get(min_role,0):
                raise HTTPException(status_code=403, detail=f"Requires project role >= {min_role}")
            return ctx
        return _dep
    else:
        def _dep(ctx=Depends(get_project_ctx)):
            user=ctx["user"]
            # global admin overrides
            if user.get("role")=="admin":
                return ctx
            role=ctx.get("project_role")
            if not role:
                raise HTTPException(status_code=403, detail="Not a member of this project")
            if ROLE_ORDER.get(role,0) < ROLE_ORDER.get(min_role,0):
                raise HTTPException(status_code=403, detail=f"Requires project role >= {min_role}")
            return ctx
        return _dep
