import os
from app.templates_store import create_template
from app.rubrics import create_rubric
from app.policies import create_policy

SAMPLES_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "samples")
os.makedirs(SAMPLES_DIR, exist_ok=True)

def ensure_samples():
    # Create default sample files if missing
    hld_md = os.path.join(SAMPLES_DIR, "HLD_template.md")
    if not os.path.exists(hld_md):
        open(hld_md,"w",encoding="utf-8").write("""# {{TITLE}}

## Executive Summary
## Context
## Target Architecture
```mermaid
flowchart LR
  A[Users] --> B[App]
  B --> C[(Snowflake)]
```
## Security
## NFRs
## Migration Plan
## Validation Strategy
## Risks & Decisions
""")
    rubric = os.path.join(SAMPLES_DIR, "rubric_security.yaml")
    if not os.path.exists(rubric):
        open(rubric,"w",encoding="utf-8").write("""rubric_name: Security + Architecture Quality
version: 1
criteria:
  - id: sec_controls
    name: Security controls present
    description: Mentions IAM/RBAC, encryption, audit logging.
    max_score: 5
  - id: nfrs
    name: NFRs addressed
    description: Performance, availability, scalability, DR, observability.
    max_score: 5
pass_threshold: 7
""")
    policy = os.path.join(SAMPLES_DIR, "policy_publish.yaml")
    if not os.path.exists(policy):
        open(policy,"w",encoding="utf-8").write("""policy_name: Publish Gate - Must be Ready
require:
  - type: contains_any
    artifact: MAIN
    terms: ["IAM", "RBAC", "encryption", "logging"]
deny:
  - type: contains
    artifact: MAIN
    term: "TBD"
""")

def seed_project(project_id: str):
    ensure_samples()
    # Template
    hld_path=os.path.join(SAMPLES_DIR,"HLD_template.md")
    b=open(hld_path,"rb").read()
    tpl_id=create_template(project_id, "HLD_template.md", b, doc_type="HLD",
                           required_sections=["Executive Summary","Context","Target Architecture","Security","NFRs","Migration Plan","Validation Strategy","Risks & Decisions"],
                           required_diagrams=["workflow","dataflow","deployment"])
    # Rubric
    rb_path=os.path.join(SAMPLES_DIR,"rubric_security.yaml")
    rb_id=create_rubric(project_id, "rubric_security.yaml", open(rb_path,"rb").read())
    # Policy
    pol_path=os.path.join(SAMPLES_DIR,"policy_publish.yaml")
    pol_id=create_policy(project_id, "policy_publish.yaml", open(pol_path,"rb").read())
    return {"template_id": tpl_id, "rubric_id": rb_id, "policy_id": pol_id}
