from app.llm import call_llm
import re, json

ARTIFACTS = ["HLD","LLD","TSA","migration_plan","validation_strategy","org_chart","workflow","dataflow","architecture_review_pack","new_architecture"]

def classify_intent(goal: str):
    prompt = f"""You are an intent classifier for an enterprise architecture generator.
Allowed list: {ARTIFACTS}
Goal:
{goal}
Return ONLY JSON like: {{"artifacts":["HLD","migration_plan"]}}
"""
    txt = call_llm(prompt)
    try: return json.loads(txt)
    except:
        m = re.search(r'\{.*\}', txt, re.S)
        if m:
            try: return json.loads(m.group(0))
            except: pass
    g=goal.lower()
    out=[a for a in ARTIFACTS if a.lower().replace("_"," ") in g or a.lower() in g]
    return {"artifacts": out or ["HLD","LLD","TSA","migration_plan","validation_strategy","workflow","dataflow"]}
