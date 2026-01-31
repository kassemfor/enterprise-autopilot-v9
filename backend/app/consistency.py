import re, json
from app.llm import call_llm

def _extract_terms(text: str):
    # naive: capture Title Case phrases and ALLCAPS tokens
    if not text: 
        return set()
    tc = set(re.findall(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3}\b", text))
    ac = set(re.findall(r"\b[A-Z]{3,}\b", text))
    # focus on likely architecture nouns
    stop = {"The","This","That","And","With","For","From","When","Where","Which","Approach"}
    tc = {t for t in tc if t.split()[0] not in stop and len(t) <= 40}
    return set(list(tc)[:200]) | set(list(ac)[:200])

def _jaccard(a:set, b:set):
    if not a and not b: return 1.0
    if not a or not b: return 0.0
    return len(a & b) / max(1, len(a | b))

def deterministic_drift(hld:str, lld:str, tsa:str):
    a=_extract_terms(hld); b=_extract_terms(lld); c=_extract_terms(tsa)
    ab=_jaccard(a,b); ac=_jaccard(a,c); bc=_jaccard(b,c)
    issues=[]
    if ab < 0.25:
        issues.append({"severity":"high","type":"term_drift","pair":"HLD vs LLD","detail":f"Low overlap of key terms ({ab:.2f}). Consider aligning component/entity names."})
    if ac < 0.25:
        issues.append({"severity":"high","type":"term_drift","pair":"HLD vs TSA","detail":f"Low overlap of key terms ({ac:.2f}). Consider aligning deployment/components/security."})
    if bc < 0.25:
        issues.append({"severity":"medium","type":"term_drift","pair":"LLD vs TSA","detail":f"Low overlap of key terms ({bc:.2f}). Consider aligning implementation vs deployment."})
    return issues

def llm_consistency_report(goal:str, artifacts:dict):
    hld=artifacts.get("HLD","")
    lld=artifacts.get("LLD","")
    tsa=artifacts.get("TSA","")
    mig=artifacts.get("migration_plan","")
    val=artifacts.get("validation_strategy","")
    prompt = f"""You are an enterprise architecture reviewer. Compare these artifacts and find inconsistencies.
Goal:
{goal}

HLD:
{hld}

LLD:
{lld}

TSA:
{tsa}

Migration Plan:
{mig}

Validation Strategy:
{val}

Return ONLY JSON with:
{{
  "issues":[{{"severity":"high|medium|low","area":"naming|security|data|integration|migration|validation|nfr","description":"...","recommendation":"...","impacted_artifacts":["HLD"]}}],
  "summary":"...",
  "auto_fix_plan":["step1","step2"]
}}
"""
    txt = call_llm(prompt)
    try:
        return json.loads(txt)
    except Exception:
        m=re.search(r"\{.*\}", txt, re.S)
        if m:
            try: return json.loads(m.group(0))
            except: pass
    return {"issues": [], "summary":"(Could not parse report)", "auto_fix_plan":[]}

def build_report(goal:str, artifacts:dict):
    det = deterministic_drift(artifacts.get("HLD",""), artifacts.get("LLD",""), artifacts.get("TSA",""))
    llm = llm_consistency_report(goal, artifacts)
    issues = det + (llm.get("issues") or [])
    return {
        "issues": issues,
        "summary": llm.get("summary") or "",
        "auto_fix_plan": llm.get("auto_fix_plan") or []
    }

def auto_fix(goal:str, artifacts:dict, report:dict):
    prompt = f"""Revise the artifacts to resolve the following issues, keeping enterprise tone and preserving structure.
Issues:
{json.dumps(report.get("issues",[]), ensure_ascii=False, indent=2)}

Artifacts (JSON):
{json.dumps(artifacts, ensure_ascii=False)}

Return ONLY JSON of updated artifacts with same keys.
"""
    txt = call_llm(prompt)
    try:
        upd = json.loads(txt)
        if isinstance(upd, dict):
            return upd
    except Exception:
        m=re.search(r"\{.*\}", txt, re.S)
        if m:
            try:
                upd=json.loads(m.group(0))
                if isinstance(upd, dict): return upd
            except: pass
    return artifacts


def run_consistency_checks(outputs: list) -> dict:
    """
    Run consistency checks on generated outputs.
    Wrapper that extracts artifacts from outputs and calls build_report.
    
    Args:
        outputs: List of output dicts containing artifacts
        
    Returns:
        Combined consistency report
    """
    all_artifacts = {}
    goal = ""
    
    for out in outputs:
        artifacts = out.get("artifacts", {})
        all_artifacts.update(artifacts)
        if not goal:
            goal = out.get("goal", "")
    
    if not all_artifacts:
        return {"issues": [], "summary": "No artifacts to check", "auto_fix_plan": []}
    
    return build_report(goal, all_artifacts)
