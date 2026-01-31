from typing import Dict
from app.docx_fill import embed_diagrams

def embed_into_docx_file(docx_path: str, diagrams: Dict[str, bytes]) -> str:
    with open(docx_path, "rb") as f:
        b = f.read()
    out = embed_diagrams(b, diagrams)
    with open(docx_path, "wb") as f:
        f.write(out)
    return docx_path
