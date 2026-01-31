import os, re
from docx import Document
from app.parsers import extract_docx_outline
from app.docx_fill import fill_placeholders

def _normalize(s: str) -> str:
    return re.sub(r'\W+',' ', (s or '').strip().lower()).strip()

def split_into_sections(text: str):
    lines = [l.strip() for l in (text or "").split("\n") if l.strip()]
    if not lines: return {}
    sections = {}
    current = None
    for l in lines:
        is_heading = (len(l) <= 60 and (l.endswith(':') or l.isupper() or (l[:1].isalpha() and l == l.title())))
        if is_heading:
            h = l[:-1] if l.endswith(':') else l
            current = h
            sections.setdefault(current, [])
        else:
            if current is None:
                current = "Body"
                sections.setdefault(current, [])
            sections[current].append(l)
    return {k: "\n".join(v).strip() for k,v in sections.items()}

def render_docx_simple(title: str, artifacts: dict, out_path: str):
    doc = Document()
    doc.add_heading(title, level=0)
    for name, text in artifacts.items():
        doc.add_heading(str(name), level=1)
        for block in str(text).split("\n"):
            if block.strip():
                doc.add_paragraph(block.strip())
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    doc.save(out_path)
    return out_path

def render_docx_from_template_outline(template_bytes: bytes, artifacts: dict, out_path: str):
    outline = extract_docx_outline(template_bytes)
    merged = "\n\n".join([f"{k}\n{v}" for k,v in artifacts.items()])
    sections = split_into_sections(merged)
    norm_map = {_normalize(k): k for k in sections.keys()}

    doc = Document()
    doc.add_heading("Generated (Template-Mapped)", level=0)

    if not outline:
        return render_docx_simple("Generated", artifacts, out_path)

    for lvl, heading in outline:
        doc.add_heading(heading, level=min(max(lvl,1),4))
        key = norm_map.get(_normalize(heading))
        if key and sections.get(key):
            for para in sections[key].split("\n"):
                if para.strip():
                    doc.add_paragraph(para.strip())
        else:
            doc.add_paragraph("(TBD - not provided by generator)")

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    doc.save(out_path)
    return out_path

def render_docx_with_placeholders(template_bytes: bytes, mapping: dict, out_path: str):
    filled = fill_placeholders(template_bytes, mapping)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(filled)
    return out_path
