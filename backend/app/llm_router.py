import os
from app.llm_clients import complete_any

def llm_complete(prompt: str, docs_filename=None, docs_bytes=None, context=None) -> str:
    # V9: re-use existing multi-provider client adapter
    return complete_any(prompt, docs_filename=docs_filename, docs_bytes=docs_bytes, context=context or {})
