def map_goal_to_sections(goal: str, doc_type: str="GENERIC", outline=None, required_sections=None):
    outline = outline or []
    required_sections = required_sections or []
    sections = []
    if outline:
        sections = [o.get("text") if isinstance(o, dict) else str(o) for o in outline][:20]
    if not sections and required_sections:
        sections = required_sections
    if not sections:
        sections = ["Executive Summary","Context","Scope","Architecture Overview","Security","NFRs","Migration Plan","Validation Strategy","Risks","Appendix"]
    return {"doc_type": doc_type, "sections": sections}
