import os, json, zipfile, hashlib, hmac
from app.runs import load_run, run_dir
from app.reviews import list_reviews
from app.policies import load_policy_yaml
from app.policy_eval import evaluate_policy

def _sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

def _hmac_hex(key: str, msg: bytes) -> str:
    return hmac.new(key.encode("utf-8"), msg, hashlib.sha256).hexdigest()

def can_publish(run: dict, policy_id: str="") -> tuple[bool, list[str], dict | None]:
    reasons=[]
    reviews = list_reviews(run.get("run_id",""))
    if not any((r.get("decision")=="approve") for r in reviews):
        reasons.append("No approving review found.")

    scoring = run.get("scoring", {}) or {}
    scoring_enabled = bool(scoring.get("enabled"))
    if scoring_enabled:
        outs = run.get("outputs") or []
        gates=[]
        if scoring.get("quality_gate"):
            gates.append(scoring["quality_gate"])
        gates.extend([o.get("quality_gate") for o in outs if o.get("quality_gate")])

        if not gates:
            reasons.append("Scoring enabled but no quality_gate result present.")
        else:
            if any(g.get("pass") is False for g in gates):
                reasons.append("Quality gate failed (rubric score).")

    policy_result=None
    if policy_id:
        project_id = run.get("project_id","")
        pol = load_policy_yaml(project_id, policy_id)
        policy_result = evaluate_policy(pol, run)
        if not policy_result.get("pass"):
            reasons.append("Policy-as-code check failed.")
    return (len(reasons)==0), reasons, policy_result

def publish_run(run_id: str, signing_key: str, policy_id: str=""):
    run = load_run(run_id)
    if not run:
        return {"error":"run not found"}
    ok, reasons, policy_result = can_publish(run, policy_id=policy_id)
    if not ok:
        return {"error":"cannot publish", "reasons": reasons, "policy_result": policy_result}

    rdir = run_dir(run_id)
    pack_path = os.path.join(rdir, "published_pack.zip")
    bundle = os.path.join(rdir, "bundle.zip")
    if not os.path.exists(bundle):
        return {"error":"bundle.zip missing"}

    manifest = {"run_id": run_id, "project_id": run.get("project_id",""), "files": {}, "policy_id": policy_id or ""}

    with zipfile.ZipFile(pack_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        run_json_path = os.path.join(os.getenv("RUNS_DIR","./data/runs"), f"{run_id}.json")
        if os.path.exists(run_json_path):
            b=open(run_json_path,"rb").read()
            manifest["files"][f"{run_id}.json"]={"sha256": _sha256_bytes(b)}
            z.writestr(f"{run_id}.json", b)

        with zipfile.ZipFile(bundle, "r") as zb:
            for info in zb.infolist():
                if info.is_dir():
                    continue
                b=zb.read(info.filename)
                name=f"bundle/{info.filename}"
                manifest["files"][name]={"sha256": _sha256_bytes(b)}
                z.writestr(name, b)

        if policy_result is not None:
            pb=json.dumps(policy_result, ensure_ascii=False, indent=2).encode("utf-8")
            manifest["files"]["policy_result.json"]={"sha256": _sha256_bytes(pb)}
            z.writestr("policy_result.json", pb)

        manifest_bytes = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")
        sig = _hmac_hex(signing_key, manifest_bytes)
        z.writestr("manifest.json", manifest_bytes)
        z.writestr("signature.txt", sig + "\n")

    return {"ok": True, "download": f"/runs/{run_id}/file/published_pack.zip", "manifest": manifest, "policy_result": policy_result}
