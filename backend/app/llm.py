import os, requests, json
from openai import OpenAI

def _openai_client():
    return OpenAI(api_key=os.getenv("OPENAI_API_KEY","EMPTY"), base_url=os.getenv("OPENAI_BASE_URL") or None)

def call_llm(prompt: str) -> str:
    provider = os.getenv("LLM_PROVIDER","openai").lower()

    if provider == "mock":
        if "intent classifier" in prompt.lower() and "return only json" in prompt.lower():
            return json.dumps({"artifacts":["HLD","LLD","TSA","migration_plan","validation_strategy","workflow","dataflow","architecture_review_pack"]})
        return (
            "Executive Summary\n\nContext\n\nTarget Architecture\n\nSecurity\n\nNFRs\n\n"
            "Risks\n\nMigration Plan\n\nValidation Strategy\n\nApproval\n"
        )

    if provider == "ollama":
        model = os.getenv("OLLAMA_MODEL","llama3")
        r = requests.post("http://localhost:11434/api/generate", json={"model": model, "prompt": prompt, "stream": False}, timeout=180)
        r.raise_for_status()
        return r.json().get("response","")

    if provider == "lmstudio":
        base = os.getenv("LMSTUDIO_BASE_URL","http://localhost:1234/v1")
        model = os.getenv("LMSTUDIO_MODEL","local-model")
        r = requests.post(f"{base}/chat/completions", json={
            "model": model,
            "messages": [{"role":"user","content": prompt}],
            "temperature": 0.2
        }, timeout=180)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]

    if provider == "openrouter":
        key = os.getenv("OPENROUTER_API_KEY","")
        model = os.getenv("OPENROUTER_MODEL","openai/gpt-4o-mini")
        r = requests.post("https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}", "Content-Type":"application/json"},
            json={"model": model, "messages":[{"role":"user","content": prompt}], "temperature": 0.2},
            timeout=180
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]

    model = os.getenv("OPENAI_MODEL","gpt-4o-mini")
    client = _openai_client()
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role":"user","content": prompt}],
        temperature=0.2,
    )
    return resp.choices[0].message.content
