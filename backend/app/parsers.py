import io, re
from docx import Document as DocxDocument
from pypdf import PdfReader

def extract_text(filename: str, content: bytes) -> str:
    name = (filename or "").lower()
    if name.endswith(".docx"):
        try:
            doc = DocxDocument(io.BytesIO(content))
            return "\n".join([p.text.strip() for p in doc.paragraphs if p.text and p.text.strip()])
        except Exception:
            return "(Failed to parse DOCX)"
    if name.endswith(".pdf"):
        try:
            reader = PdfReader(io.BytesIO(content))
            out=[]
            for page in reader.pages:
                t = page.extract_text() or ""
                if t.strip(): out.append(t.strip())
            return "\n\n".join(out)
        except Exception:
            return "(Failed to parse PDF)"
    return content.decode(errors="ignore")

def extract_docx_outline(docx_bytes: bytes):
    doc = DocxDocument(io.BytesIO(docx_bytes))
    outline=[]
    for p in doc.paragraphs:
        style = (p.style.name or "").lower() if p.style else ""
        txt = (p.text or "").strip()
        if not txt:
            continue
        if style.startswith("heading"):
            parts = style.split()
            lvl = 1
            if len(parts) > 1 and parts[1].isdigit():
                lvl = int(parts[1])
            outline.append((lvl, txt))
    return outline

def discover_placeholders_docx(docx_bytes: bytes):
    doc = DocxDocument(io.BytesIO(docx_bytes))
    txt = "\n".join([p.text for p in doc.paragraphs])
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                txt += "\n" + "\n".join([p.text for p in cell.paragraphs])
    text_keys = sorted(set([m.group(1).strip() for m in re.finditer(r"\{\{([^}]+)\}\}", txt)]))
    diagram_keys = sorted(set([m.group(1).strip() for m in re.finditer(r"\[\[DIAGRAM:([^\]|]+)", txt)]))
    return {"text_placeholders": text_keys, "diagram_placeholders": diagram_keys}
