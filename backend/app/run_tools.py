import os, json, difflib

def list_runs(runs_dir: str):
    items=[]
    if not os.path.exists(runs_dir):
        return []
    for fn in os.listdir(runs_dir):
        if fn.startswith("run_") and fn.endswith(".json"):
            path=os.path.join(runs_dir, fn)
            try:
                with open(path,"r",encoding="utf-8") as f:
                    r=json.load(f)
                items.append({
                    "run_id": r.get("run_id"),
                    "goal": (r.get("goal","")[:160] + ("…" if len(r.get("goal",""))>160 else "")),
                    "created_at": os.path.getmtime(path),
                    "templates": r.get("templates",[]),
                    "consistency": r.get("consistency",{}),
                    "scoring": r.get("scoring",{})
                })
            except:
                pass
    items.sort(key=lambda x: x.get("created_at",0), reverse=True)
    return items

def _merged_artifacts(run: dict):
    outs = run.get("outputs") or []
    merged={}
    for o in outs:
        arts=o.get("artifacts") or {}
        for k,v in arts.items():
            merged.setdefault(k, "")
            merged[k] += ("\n\n" + str(v)) if merged[k] else str(v)
    return merged

def diff_runs(run_a: dict, run_b: dict):
    a=_merged_artifacts(run_a); b=_merged_artifacts(run_b)
    keys=sorted(set(a.keys()) | set(b.keys()))
    diffs={}
    for k in keys:
        ta=str(a.get(k,"")).splitlines(keepends=True)
        tb=str(b.get(k,"")).splitlines(keepends=True)
        d=difflib.unified_diff(ta, tb, fromfile=f"{run_a.get('run_id')}:{k}", tofile=f"{run_b.get('run_id')}:{k}", lineterm="")
        diffs[k]="".join([line+"\n" for line in d])
    return diffs
