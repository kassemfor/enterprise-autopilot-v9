import re

def evaluate_policy(policy: dict, run: dict) -> dict:
    """Simple policy-as-code.

YAML example:
policy_name: "Publish Gate"
require:
  - type: contains_any
    artifact: HLD
    terms: ["IAM", "encryption", "logging"]
  - type: contains
    artifact: TSA
    term: "CI/CD"
deny:
  - type: contains
    artifact: HLD
    term: "TBD"

Rules supported:
- contains: term
- contains_any: terms[]
artifact can be 'HLD','LLD','TSA','*' (search all artifacts)
"""
    require = policy.get("require", []) or []
    deny = policy.get("deny", []) or []

    # merge all artifacts across outputs
    merged={}
    for out in (run.get("outputs") or []):
        for k,v in (out.get("artifacts") or {}).items():
            merged.setdefault(k, "")
            merged[k] += ("\n\n"+str(v)) if merged[k] else str(v)

    def get_text(artifact):
        if artifact=="*":
            return "\n\n".join([str(v) for v in merged.values()])
        return str(merged.get(artifact,""))

    def has(text, term):
        return re.search(re.escape(term), text, re.IGNORECASE) is not None

    findings=[]
    ok=True

    for r in require:
        rtype=r.get("type")
        art=r.get("artifact","*")
        text=get_text(art)
        if rtype=="contains":
            term=r.get("term","")
            passed=bool(term and has(text, term))
            if not passed: ok=False
            findings.append({"kind":"require","rule":r,"pass":passed})
        elif rtype=="contains_any":
            terms=r.get("terms") or []
            passed=any(has(text,t) for t in terms if t)
            if not passed: ok=False
            findings.append({"kind":"require","rule":r,"pass":passed})
        else:
            ok=False
            findings.append({"kind":"require","rule":r,"pass":False,"error":"unknown rule type"})

    for r in deny:
        rtype=r.get("type")
        art=r.get("artifact","*")
        text=get_text(art)
        if rtype=="contains":
            term=r.get("term","")
            violated=bool(term and has(text, term))
            if violated: ok=False
            findings.append({"kind":"deny","rule":r,"pass":not violated})
        else:
            ok=False
            findings.append({"kind":"deny","rule":r,"pass":False,"error":"unknown rule type"})

    return {"pass": ok, "findings": findings, "policy_name": policy.get("policy_name","Policy")}
