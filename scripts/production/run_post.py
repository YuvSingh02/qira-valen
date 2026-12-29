#!/usr/bin/env python3
"""Instagram production runner. run_post.py build|collect CONFIG ID [ID...]   ID = slide_attempt, e.g. S01_a1 (every attempt has its own prompt and seed in the config).
Mick's original Krea 2 workflow, V2 evaluation settings. "character": false bypasses the LoRA node completely and the prompt must not hold the trigger."""
import copy, hashlib, json, shutil, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; cmd, cfg, *ids = sys.argv[1:]; c = json.load(open(R / cfg)); W = Path(c["work"]); O = Path("/workspace/acfs-env/ComfyUI/output"); J = {x["id"]: x for x in c["attempts"]}; assert ids and all(i in J for i in ids) and len(J) <= c["budget"]
name = lambda x: f"{x['id']}_s{x['seed']}"; T = "Q1r4V4l3n"
if cmd == "build":
    raw = Path("/workspace/acfs/workflows/original/260713_MICKMUMPITZ_KREA-2-IMG_1-0.json").read_bytes(); assert hashlib.sha256(raw).hexdigest() == "e36c85f2a15f5ce0a701af4db1f5cfe85f4bdad7e205609831dc5580fefbe8af"; o = json.loads(raw); (W / "wf").mkdir(parents=True, exist_ok=True); plan = []
    for i in ids:
        x = J[i]; w = copy.deepcopy(o); N = {n["id"]: n for n in w["nodes"]}; V = {k: n["widgets_values"] for k, n in N.items() if n.get("widgets_values")}; V[1][0] = c["model"]; V[28][:2] = [c["lora"], c["strength"]]; V[4][0] = x["prompt"]; V[6][:2] = c["size"]; V[7][:3] = [x["seed"], "fixed", c["steps"]]; V[20][0] = f"{c['tag']}/{name(x)}"
        if x["character"]: assert x["prompt"].startswith(c["identity"]) and x["prompt"].count(T) == 1
        else: assert T not in x["prompt"]; N[28]["mode"] = 4
        assert V[7][3:6] == [1, "er_sde", "simple"] and V[29][2] == .02; f = W / "wf" / f"{name(x)}.json"; assert not f.exists(), f; f.write_text(json.dumps(w)); plan.append(dict(file=str(f), step=1500, prompt_id=i, seed=x["seed"]))
    (W / "plan.json").write_text(json.dumps(plan)); print("BUILD_OK", ids); sys.exit()
r = {Path(x["file"]).stem: x for x in map(json.loads, (W / "run/results.jsonl").read_text().splitlines())}; (W / "png").mkdir(exist_ok=True); m = W / "manifest.json"; man = json.loads(m.read_text()) if m.exists() else []
for i in ids:
    x = J[i]; k = name(x); j = json.load(open(W / "run/sent" / f"{k}.json")); on = "28" in j; assert r[k]["status"] == "success" and j["4"]["inputs"]["text"] == x["prompt"] and j["7"]["inputs"]["seed"] == x["seed"] and on == x["character"], (k, on)
    if on: assert j["28"]["inputs"]["lora_name"] == c["lora"] and j["28"]["inputs"]["strength_model"] == c["strength"]
    z = r[k]["outputs"][0]; f = W / "png" / f"{k}.png"; shutil.copyfile(O / z["subfolder"] / z["filename"], f); man.append(dict(x, file=f.name, lora_in_job=on, seconds=r[k]["seconds"], sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
m.write_text(json.dumps(man, indent=1)); print("COLLECT_OK", len(man), "total |", round(sum(x["seconds"] for x in man)), "s | LoRA in job:", {x["id"]: x["lora_in_job"] for x in man})
