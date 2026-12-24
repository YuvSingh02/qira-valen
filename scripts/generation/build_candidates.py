#!/usr/bin/env python3
"""Working copies for the 12 Qira Valen candidates. Base: the F05 project's Phase 2 copy of Mick's Krea 2 IMG graph
(LoRA #28 bypassed; sha-checked, never modified). Only #4 text, #7 seed and #20 filename prefix may change."""
import argparse, copy, hashlib, json, pathlib
BASE_WF = "workflows/working/260713_MICKMUMPITZ_KREA-2-IMG_1-0__phase2-candidates.json"
BASE_SHA = "7f3cdb32c51ad57f8084c699e77ffbe08f72f59d61634740475a5322f3bb4174"
ap = argparse.ArgumentParser()
ap.add_argument("--source", default="/workspace/acfs"); ap.add_argument("--config", default="configs/candidates_round1.json")
ap.add_argument("--out", default="workflows/candidates_round1"); a = ap.parse_args()
raw = (pathlib.Path(a.source) / BASE_WF).read_bytes()
assert hashlib.sha256(raw).hexdigest() == BASE_SHA, "base workflow changed"
base = json.loads(raw); cfg = json.load(open(a.config)); out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
N = {n["id"]: n for n in base["nodes"]}
assert N[28]["mode"] == 4 and N[7]["widgets_values"][1:] == ["fixed", 10, 1, "er_sde", "simple", 1]
assert N[6]["widgets_values"] == [1088, 1440, 1] and N[1]["widgets_values"][0] == "krea2_turbo_fp8_scaled.safetensors"
seeds = [c["seed"] for c in cfg["candidates"]]; assert len(seeds) == len(set(seeds)) == 12
plan = []; tag = cfg.get("tag", "round1")
text = lambda c: c.get("prompt") or cfg["shared_template"].format(face=c["face"], hair=c["hair"])
assert len({text(c) for c in cfg["candidates"]}) == 12
for c in cfg["candidates"]:
    w = copy.deepcopy(base); M = {n["id"]: n for n in w["nodes"]}
    M[4]["widgets_values"][0] = text(c)
    M[7]["widgets_values"][0] = c["seed"]
    M[20]["widgets_values"][0] = f"qira/{tag}/{c['id']}_s{c['seed']}"
    chk = copy.deepcopy(w); K = {n["id"]: n for n in chk["nodes"]}
    for i in (4, 7, 20): K[i]["widgets_values"][0] = N[i]["widgets_values"][0]
    assert chk == base, "unexpected change"
    f = out / f"{c['id']}.json"; f.write_text(json.dumps(w, indent=2))
    plan.append({"file": str(f.resolve()), "step": None, "prompt_id": c["id"], "seed": c["seed"]})
pathlib.Path(out / "plan.json").write_text(json.dumps(plan, indent=1)); print("WORKFLOWS_OK", len(plan))
