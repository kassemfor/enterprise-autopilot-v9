import os

PROJECTS_DIR = os.getenv("PROJECTS_DIR","./data/projects")

def project_dir(project_id: str) -> str:
    d = os.path.join(PROJECTS_DIR, project_id)
    os.makedirs(d, exist_ok=True)
    for sub in ["templates","rubrics","policies"]:
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    return d

def templates_dir(project_id: str) -> str:
    return os.path.join(project_dir(project_id), "templates")

def rubrics_dir(project_id: str) -> str:
    return os.path.join(project_dir(project_id), "rubrics")

def policies_dir(project_id: str) -> str:
    return os.path.join(project_dir(project_id), "policies")

def packs_path(project_id: str) -> str:
    return os.path.join(project_dir(project_id), "template_packs.enc")

def templates_meta_path(project_id: str) -> str:
    return os.path.join(project_dir(project_id), "templates.enc")

def rubrics_meta_path(project_id: str) -> str:
    return os.path.join(project_dir(project_id), "rubrics.enc")

def policies_meta_path(project_id: str) -> str:
    return os.path.join(project_dir(project_id), "policies.enc")
