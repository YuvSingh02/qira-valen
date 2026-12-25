#!/usr/bin/env python3
"""Collect the 40 accepted V2 images with one provenance record each (model, workflow, seed, prompt, inputs, licence, sha256). No image is changed."""
import json, shutil, sys, time
from collections import Counter
from pathlib import Path
import pilot as T, pilot_ccc as K, test9b as N
D = T.Q / "dataset"; A = D / "accepted40"; shutil.rmtree(A, ignore_errors=True); A.mkdir(); C = json.load(open("configs/v2_dataset_accepted40.json")); plan = {r["id"]: r for r in json.load(open("configs/v2_dataset_plan.json"))}
log = [json.loads(l) for l in open(D / "provenance.jsonl")]; P = {r["id"]: r for r in log}
def old(row, src):
    p = T.Q / src; i = f"QV2-{row}"
    if "pilot/" in src:
        n = int(p.stem[-1]); return dict(id=p.stem, row=i, model="FLUX.2 klein 4B", workflow="direct ComfyUI graph", steps=4, seed=2616000 + n * 100 + int(row), prompt=T.scene(i, n)[1] + T.END, inputs={q.name: T.sha(q) for q in T.refs(i, n)}, licence="Apache 2.0 model")
    j = json.load(open(p.with_suffix(".json"))); PS = "2701" if "2701:" in "".join(j) else "2702"
    return dict(id=p.stem, row=i, model="FLUX.2 klein 9B FP8", workflow=f"CCC 4.01 pass {PS}", steps=20, seed=j[K.noise(j, PS)]["inputs"]["noise_seed"], prompt=j[K.text_node(j, PS)]["inputs"]["string"], inputs={v["inputs"]["image"]: T.sha(K.C / "input" / v["inputs"]["image"]) for v in j.values() if v["class_type"] == "LoadImage"}, licence="FLUX Non-Commercial v2.1 and PolyForm Noncommercial node (Q-R1, Q-R3)")
out = []
for row, e in C["images"].items():
    src = e["file"]; p = T.Q / src; r = dict(P[p.stem]) if p.stem in P and "dataset/" in src else old(row, src); s = T.sha(p); assert r.get("sha256", s) == s
    f = A / f"QV2-{row}.png"; shutil.copy(p, f); assert T.sha(f) == s; out.append({**r, "sha256": s, "source": src, "group": "klein9b" if "9B" in r["model"] else "klein4b", "plan": {k: plan[f"QV2-{row}"][k] for k in ("c", "f", "h", "v", "e", "l", "env")}, "note": e["note"]})
assert len(out) == 40 and len({r["sha256"] for r in out}) == 40; json.dump(out, open(A / "manifest.json", "w"), indent=1); (A / "SHA256SUMS").write_text("".join(f"{r['sha256']}  {r['row']}.png\n" for r in out))
t0 = int((T.Q / "ds_t0").read_text()); print("ACCEPTED", len(out), dict(Counter(r["group"] for r in out)), "from pilot", sum("dataset/" not in r["source"] for r in out))
for k, n in (("h", "hair"), ("f", "framing"), ("v", "view"), ("e", "expression"), ("l", "light"), ("c", "clothes")): print(n, dict(Counter(r["plan"][k] for r in out)))
print("ATTEMPTS", dict(Counter(r["model"][-6:] for r in log)), "generation s", {m: round(sum(r["seconds"] for r in log if m in r["model"])) for m in ("9B", "4B")}, "wall min", round((max(p.stat().st_mtime for p in D.glob("*.png")) - t0) / 60, 1), "now", round((time.time() - t0) / 60, 1))
