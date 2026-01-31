import io, re
from typing import Dict
from docx import Document
from docx.shared import Inches

PLACEHOLDER_RE = re.compile(r"\{\{([^}]+)\}\}")
DIAGRAM_RE = re.compile(r"\[\[DIAGRAM:([^\]|]+)(?:\|w=([0-9.]+))?\]\]")

def _replace_in_paragraph(paragraph, replacer):
    text = paragraph.text
    new_text = replacer(text)
    if new_text == text:
        return False
    for r in paragraph.runs:
        r.text = ""
    if paragraph.runs:
        paragraph.runs[0].text = new_text
    else:
        paragraph.add_run(new_text)
    return True

def _replace_in_table(table, replacer):
    changed=False
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                changed |= _replace_in_paragraph(p, replacer)
    return changed

def _iter_all_paragraphs(doc: Document):
    for p in doc.paragraphs:
        yield p
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    yield p

def fill_placeholders(docx_bytes: bytes, mapping: Dict[str,str]) -> bytes:
    doc = Document(io.BytesIO(docx_bytes))

    def replacer(text: str) -> str:
        def sub(m):
            key = m.group(1).strip()
            return str(mapping.get(key, mapping.get(key.lower(), m.group(0))))
        return PLACEHOLDER_RE.sub(sub, text)

    for p in doc.paragraphs:
        _replace_in_paragraph(p, replacer)
    for t in doc.tables:
        _replace_in_table(t, replacer)

    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()

def embed_diagrams(docx_bytes: bytes, diagrams: Dict[str, bytes], default_width_inches: float=6.0) -> bytes:
    doc = Document(io.BytesIO(docx_bytes))

    def handle_paragraph(p):
        txt = p.text or ""
        m = DIAGRAM_RE.search(txt)
        if not m:
            return False
        key = m.group(1).strip()
        w = float(m.group(2)) if m.group(2) else default_width_inches
        img = diagrams.get(key)
        if not img:
            return False
        for r in p.runs:
            r.text = ""
        p.add_run(f"{key} diagram:")
        p.add_run().add_break()
        p.add_run().add_picture(io.BytesIO(img), width=Inches(w))
        return True

    for p in _iter_all_paragraphs(doc):
        handle_paragraph(p)

    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()
