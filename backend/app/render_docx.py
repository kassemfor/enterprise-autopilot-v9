"""
DOCX Rendering module.
Converts generated artifacts to DOCX format.
"""
import os
from app.render import render_docx_simple, render_docx_from_template_outline, render_docx_with_placeholders
from app.runs import run_dir
from app.templates_store import read_template_bytes


def render_docx_from_artifacts(output: dict, run_id: str) -> str:
    """
    Render a DOCX file from generated artifacts.
    
    Args:
        output: Dict containing template_id, artifacts, and optionally filled_placeholders
        run_id: The run ID for output directory
        
    Returns:
        Path to the generated DOCX file, or empty string on failure
    """
    template_id = output.get("template_id", "output")
    artifacts = output.get("artifacts", {})
    project_id = output.get("project_id", "")
    
    if not artifacts:
        return ""
    
    rdir = run_dir(run_id)
    os.makedirs(rdir, exist_ok=True)
    
    out_filename = f"{template_id}.docx"
    out_path = os.path.join(rdir, out_filename)
    
    # Check if we have filled placeholders to use template rendering
    filled_placeholders = output.get("filled_placeholders")
    if filled_placeholders:
        try:
            template_bytes = read_template_bytes(project_id, template_id)
            if template_bytes:
                return render_docx_with_placeholders(template_bytes, filled_placeholders, out_path)
        except Exception:
            pass
    
    # Try template-mapped rendering if template available
    try:
        template_bytes = read_template_bytes(project_id, template_id)
        if template_bytes:
            return render_docx_from_template_outline(template_bytes, artifacts, out_path)
    except Exception:
        pass
    
    # Fallback to simple rendering
    title = output.get("title", template_id)
    return render_docx_simple(title, artifacts, out_path)
