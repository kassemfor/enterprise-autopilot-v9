from typing import List
from app.templates_store import get_template, read_template_text
from app.template_mapper import map_goal_to_sections
from app.llm_router import llm_complete
from app.placeholders import fill_placeholders

def build_outputs_from_goal(goal: str, template_ids: List[str], docs_filename, docs_bytes,
                           project_id: str="", map_to_template: bool=True, placeholder_fill: bool=True):
    outputs=[]
    for tid in template_ids:
        tmeta = get_template(project_id, tid)
        doc_type = (tmeta.get("doc_type") if tmeta else "GENERIC")
        template_text = read_template_text(project_id, tid) if tmeta else ""
        outline = (tmeta.get("outline") if tmeta else []) or []
        required_sections = (tmeta.get("required_sections") if tmeta else []) or []
        required_diagrams = (tmeta.get("required_diagrams") if tmeta else []) or []

        mapping = map_goal_to_sections(goal, doc_type=doc_type, outline=outline, required_sections=required_sections) if map_to_template else {}
        # Ask LLM to draft
        prompt = f"""You are an enterprise solution/data architect assistant.
Create a high-quality {doc_type} document.
Goal/requirements:
{goal}

If provided, follow these sections (in order where possible):
{mapping.get('sections', required_sections)}

Include diagrams as Mermaid code blocks when relevant using keys: {required_diagrams}
Return Markdown with headings, and include Mermaid blocks fenced with ```mermaid.
"""
        draft = llm_complete(prompt, docs_filename=docs_filename, docs_bytes=docs_bytes, context=mapping)
        artifacts={"MAIN": draft}
        if placeholder_fill and tmeta and (tmeta.get("placeholders") or {}).get("text_placeholders"):
            artifacts = fill_placeholders(artifacts, tmeta.get("placeholders") or {}, goal)

        outputs.append({
            "template_id": tid,
            "doc_type": doc_type,
            "mapping": mapping,
            "artifacts": artifacts,
            "project_id": project_id,
            "goal": goal
        })
    return outputs
