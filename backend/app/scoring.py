import re, json
from app.llm import call_llm

def score_with_rubric(goal: str, artifacts: dict, rubric: dict):
    prompt = f"""You are a strict enterprise architecture reviewer.
Goal:
{goal}

Rubric (JSON):
{json.dumps(rubric, ensure_ascii=False, indent=2)}

Artifacts (JSON):
{json.dumps(artifacts, ensure_ascii=False)}

Return ONLY JSON:
{{
  "overall_score": 0.0-1.0,
  "threshold": 0.0-1.0,
  "pass": true/false,
  "artifact_scores": {{
    "HLD": {{"score":0.0-1.0, "criteria":[{{"id":"...","score":0.0-1.0,"notes":"...","evidence":"..."}}]}},
    "LLD": ...
  }},
  "top_gaps": ["..."],
  "recommendations": ["..."]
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
    return {"overall_score": 0.0, "threshold": float(rubric.get("pass_threshold", rubric.get("threshold",0.75))), "pass": False,
            "artifact_scores": {}, "top_gaps":["Could not parse scorer output"], "recommendations":[]}


def score_outputs_with_rubric(outputs: list, rubric: dict) -> list:
    """
    Score outputs against a rubric and add scoring info to each output.
    
    Args:
        outputs: List of output dicts containing artifacts
        rubric: Rubric dict with criteria
        
    Returns:
        Updated outputs list with scoring added
    """
    all_artifacts = {}
    goal = ""
    
    for out in outputs:
        artifacts = out.get("artifacts", {})
        all_artifacts.update(artifacts)
        if not goal:
            goal = out.get("goal", "")
    
    if not all_artifacts:
        return outputs
    
    score_result = score_with_rubric(goal, all_artifacts, rubric)
    # Normalize threshold and pass flags
    threshold = float(score_result.get("threshold") or rubric.get("pass_threshold", rubric.get("threshold", 0.75)) or 0.75)
    overall_score = float(score_result.get("overall_score") or 0.0)
    score_result["threshold"] = threshold
    score_result["pass"] = bool(score_result.get("pass")) if "pass" in score_result else (overall_score >= threshold)
    quality_gate = {
        "pass": score_result["pass"],
        "overall_score": overall_score,
        "threshold": threshold,
    }
    
    # Add scoring to each output
    scored_outputs = []
    for out in outputs:
        scored_out = out.copy()
        scored_out["scoring"] = score_result
        scored_out["quality_gate"] = quality_gate
        scored_outputs.append(scored_out)
    
    return scored_outputs
