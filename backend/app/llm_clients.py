"""
LLM Clients adapter module.
Provides unified interface for multi-provider LLM completion.
"""
import os
from app.llm import call_llm

def complete_any(prompt: str, docs_filename=None, docs_bytes=None, context=None) -> str:
    """
    Unified LLM completion function that supports all configured providers.
    
    Args:
        prompt: The prompt to send to the LLM
        docs_filename: Optional filename of uploaded document
        docs_bytes: Optional bytes content of uploaded document  
        context: Optional context dictionary
        
    Returns:
        The LLM response text
    """
    # If document bytes provided, we could enhance the prompt with document content
    enhanced_prompt = prompt
    
    if docs_bytes and docs_filename:
        # Add document context to the prompt
        try:
            if docs_filename.lower().endswith('.txt'):
                doc_text = docs_bytes.decode('utf-8', errors='ignore')
                enhanced_prompt = f"Document Content ({docs_filename}):\n{doc_text[:8000]}\n\n---\n\n{prompt}"
            elif docs_filename.lower().endswith('.pdf'):
                # PDF parsing would require pypdf - keeping it simple for now
                enhanced_prompt = f"[Document attached: {docs_filename}]\n\n{prompt}"
            else:
                enhanced_prompt = f"[Document attached: {docs_filename}]\n\n{prompt}"
        except Exception:
            pass
    
    return call_llm(enhanced_prompt)
