#!/usr/bin/env python3
"""Six one-variable tests of the CLOSE-FRONT pass. Default: build and check only. Generates ONLY with --run (owner approval needed)."""
import copy, hashlib, json, shutil, sys, time
from pathlib import Path
R = Path("/workspace/qira-run"); O = R / "dataset/closeup_diagnostic"; C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"
cfg = json.load(open("configs/closeup_diagnostic.json")); S = json.load(open(R / "dataset/batch1/run/prompt_sent_by_editor.json"))["prompt"]
save = next(k for k, v in S.items() if v["class_type"] == "SaveImage" and v["inputs"]["images"][0].split(":")[0] == "2651")
keep, todo = set(), [save]
while todo:
    k = todo.pop()
    if k not in keep: keep.add(k); todo += [x[0] for x in S[k]["inputs"].values() if isinstance(x, list) and len(x) == 2 and str(x[0]) in S]
base = {k: S[k] for k in keep}; assert base["2651:616"]["inputs"]["noise_seed"] == cfg["seed"]; jobs = {}
for t in cfg["tests"]:
    p = copy.deepcopy(base)
    for n, kv in t["set"].items(): p[n]["inputs"].update(kv)
    d = {(n, i) for n in p for i in p[n]["inputs"] if p[n]["inputs"][i] != base[n]["inputs"][i]}
    assert d == {(n, i) for n, kv in t["set"].items() for i in kv} and len(t["set"]) == 1, (t["id"], d); jobs[t["id"]] = p; print(t["id"], t["variable"], "| changed:", sorted(d))
print("DIAGNOSTIC_PLAN_OK", len(jobs), "jobs,", len(base), "nodes each, one node changed per job, seed", cfg["seed"])
if "--run" not in sys.argv: print("NOTHING GENERATED"); sys.exit()
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); (O / "images").mkdir(parents=True, exist_ok=True); (O / "faces").mkdir(exist_ok=True); info = P.get(B + "/object_info"); res = []
for i, p in jobs.items():
    t0 = time.time(); h = P.run(B, p); assert h["status"]["status_str"] == "success", str(h["status"])[:900]
    im = h["outputs"][save]["images"][0]; f = O / "images" / f"{i}.png"; shutil.copy(C / "output" / im["subfolder"] / im["filename"], f); shutil.copy(f, C / f"input/qira/diag_{i}.png")
    h = P.run(B, P.crop_prompt(info, f"qira/diag_{i}.png", f"qira/diag_faces/{i}")); im = h["outputs"]["3"]["images"][0]; shutil.copy(C / "output" / im["subfolder"] / im["filename"], O / "faces" / f"{i}.png")
    res.append({"id": i, "sha256": sha(f), "seconds": round(time.time() - t0, 1)}); print(res[-1], flush=True)
json.dump({"config": cfg, "results": res}, open(O / "manifest.json", "w"), indent=1); print("DIAGNOSTIC_OK", len(res))
