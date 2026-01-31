import os, json, hashlib
import faiss
import numpy as np

RAG_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "rag")
os.makedirs(RAG_DIR, exist_ok=True)

DIM = 64
IDX_PATH = os.path.join(RAG_DIR, "index.faiss")
DOCS_PATH = os.path.join(RAG_DIR, "docs.jsonl")

def _embed(text: str):
    h = hashlib.sha256(text.encode("utf-8", errors="ignore")).digest()
    vec = [b/255.0 for b in h[:DIM]]
    arr = np.array([vec], dtype="float32")
    faiss.normalize_L2(arr)
    return arr

def _load():
    if os.path.exists(IDX_PATH):
        idx = faiss.read_index(IDX_PATH)
    else:
        idx = faiss.IndexFlatIP(DIM)
    docs=[]
    if os.path.exists(DOCS_PATH):
        with open(DOCS_PATH,"r",encoding="utf-8") as f:
            for line in f:
                try: docs.append(json.loads(line))
                except: pass
    return idx, docs

def rag_add(texts):
    idx, docs = _load()
    vecs=[]
    for t in texts:
        if not t or not str(t).strip():
            continue
        vecs.append(_embed(str(t))[0])
        docs.append({"text": str(t)})
    if vecs:
        m = np.array(vecs, dtype="float32")
        idx.add(m)
        faiss.write_index(idx, IDX_PATH)
        with open(DOCS_PATH,"w",encoding="utf-8") as f:
            for d in docs:
                f.write(json.dumps(d, ensure_ascii=False)+"\n")

def rag_search(query, k=6):
    idx, docs = _load()
    if idx.ntotal == 0:
        return []
    q = _embed(query)
    _, ids = idx.search(q, k)
    out=[]
    for i in ids[0]:
        if 0 <= i < len(docs):
            out.append(docs[i]["text"])
    return out
