import os, io, json, zipfile, time
from typing import List
from app.templates_store import list_templates, read_template_text
from app.rubrics import load_rubric_yaml
from app.generator_core import build_outputs_from_goal
from app.render_docx import render_docx_from_artifacts
from app.consistency import run_consistency_checks
from app.auto_fix import auto_fix_outputs
from app.scoring import score_outputs_with_rubric
from app.runs import save_run, run_dir

def generate(goal: str, template_ids: List[str], docs_filename, docs_bytes,
             project_id: str="",
             render_docx_flag: bool=True, map_to_template: bool=True, placeholder_fill: bool=True,
             run_consistency: bool=True, auto_fix_enabled: bool=False,
             rubric_id: str="", run_scoring: bool=True):
    """Main orchestrator. V9 stores templates/rubrics/policies in per-project dirs and encrypted meta."""
    run_id = f"run_{int(time.time())}"
    # Build outputs (delegated core)
    outputs = build_outputs_from_goal(
        goal=goal,
        template_ids=template_ids,
        docs_filename=docs_filename,
        docs_bytes=docs_bytes,
        project_id=project_id,
        map_to_template=map_to_template,
        placeholder_fill=placeholder_fill,
    )

    # Optional consistency checks
    consistency=None
    if run_consistency:
        consistency = run_consistency_checks(outputs)

    # Auto-fix
    if auto_fix_enabled:
        outputs = auto_fix_outputs(outputs, consistency or {})

    scoring={"enabled": bool(rubric_id) and bool(run_scoring), "rubric_id": rubric_id}
    if rubric_id and run_scoring:
        rubric = load_rubric_yaml(project_id, rubric_id)
        outputs = score_outputs_with_rubric(outputs, rubric)
        # aggregate scoring summary for run
        if outputs:
            scoring["result"] = outputs[0].get("scoring")
            scoring["quality_gate"] = outputs[0].get("quality_gate")

    payload={"run_id": run_id, "project_id": project_id, "goal": goal, "templates": template_ids,
             "outputs": outputs, "consistency": consistency, "scoring": scoring}

    save_run(run_id, payload)

    # Bundle
    rdir = run_dir(run_id)
    os.makedirs(rdir, exist_ok=True)
    bundle_path=os.path.join(rdir, "bundle.zip")
    with zipfile.ZipFile(bundle_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("run.json", json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"))
        for out in outputs:
            tid=out.get("template_id","")
            z.writestr(f"artifacts/{tid}.json", json.dumps(out, ensure_ascii=False, indent=2).encode("utf-8"))

    docx_files=[]
    if render_docx_flag:
        for out in outputs:
            docx_path = render_docx_from_artifacts(out, run_id=run_id)
            if docx_path:
                docx_files.append(docx_path)

    downloads={"bundle_zip": f"/runs/{run_id}/file/bundle.zip", "docx_files": [f"/runs/{run_id}/file/{os.path.basename(p)}" for p in docx_files]}
    return {"run_id": run_id, "outputs": outputs, "downloads": downloads, "consistency": consistency, "scoring": scoring}
