#!/usr/bin/env python3
"""Working copies of Mick's original Krea 2 IMG workflow, one per checkpoint x prompt x seed (F05 method, same 6 allowed widget changes, structural diff enforced)."""
import copy, hashlib, json, sys
from pathlib import Path
O = Path("/workspace/acfs/workflows/original/260713_MICKMUMPITZ_KREA-2-IMG_1-0.json"); raw = O.read_bytes(); assert hashlib.sha256(raw).hexdigest() == "e36c85f2a15f5ce0a701af4db1f5cfe85f4bdad7e205609831dc5580fefbe8af"
orig = json.loads(raw); c = json.load(open("configs/eval_prompts_v1.json")); out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); idx = {n["id"]: i for i, n in enumerate(orig["nodes"])}; assert orig["nodes"][idx[28]]["widgets_values"][1] == 0.96
def diff(a, b, p=""):
    if type(a) != type(b): return [p]
    if isinstance(a, dict): return [x for k in set(a) | set(b) for x in diff(a.get(k), b.get(k), f"{p}/{k}")]
    if isinstance(a, list): return [p] if len(a) != len(b) else [x for i, (u, v) in enumerate(zip(a, b)) for x in diff(u, v, f"{p}/{i}")]
    return [] if a == b else [p]
W = lambda i, k: f"/nodes/{idx[i]}/widgets_values/{k}"; ok = {W(1, 0), W(28, 0), W(4, 0), W(7, 0), W(7, 1), W(20, 0)}; plan = []
for st in c["checkpoints"]:                                  # grouped by checkpoint so ComfyUI reloads the LoRA only 4 times
    for sd in c["seeds"]:
        for pid, text in c["prompts"].items():
            w = copy.deepcopy(orig); N = {n["id"]: n["widgets_values"] for n in w["nodes"] if n.get("widgets_values")}; N[1][0] = "krea2_turbo_fp8_scaled.safetensors"; N[28][0] = f"qira/Q1r4V4l3n_krea2_v1_{st:09d}.safetensors"; N[4][0] = text; N[7][0] = sd; N[7][1] = "fixed"; N[20][0] = f"qira_eval1/{st}/{pid}_s{sd}"
            assert set(diff(orig, w)) <= ok; f = out / f"e1_{st}_{pid}_s{sd}.json"; f.write_text(json.dumps(w)); plan.append({"file": str(f), "step": st, "prompt_id": pid, "seed": sd})
(out / "plan.json").write_text(json.dumps(plan, indent=1)); print("WORKFLOWS_OK", len(plan))
