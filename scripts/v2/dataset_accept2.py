#!/usr/bin/env python3
"""Corrected 40: the 30 kept images are copied byte for byte from accepted40, nine are replaced, 047 stays open, 018 is relabelled. accepted40 itself stays as it was."""
import json, shutil
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import pilot as T
D = T.Q / "dataset"; F = D / "fix10"; OLD = D / "accepted40"; A = D / "accepted40_v2"; shutil.rmtree(A, ignore_errors=True); A.mkdir(); C = json.load(open("configs/v2_dataset_fix10.json")); R = C["replaced"]
def retouch(src, out, spots):
    """evens out small spots: each column is bridged linearly between the pixels above and below the box, with a soft edge"""
    a = np.asarray(Image.open(src).convert("RGB")).astype(float); r = a.copy()
    for x0, y0, x1, y1 in spots:
        t = np.linspace(0, 1, y1 - y0)[:, None, None]; top = gaussian_filter(a[y0 - 3:y0, x0:x1].mean(0), (1.2, 0)); bot = gaussian_filter(a[y1:y1 + 3, x0:x1].mean(0), (1.2, 0)); fill = top[None] * (1 - t) + bot[None] * t + np.random.default_rng(1).normal(0, 1.5, (y1 - y0, x1 - x0, 1))
        m = np.zeros((y1 - y0, x1 - x0)); q = max(1, (x1 - x0) // 6); m[q:-q, q:-q] = 1; m = np.clip(gaussian_filter(m, q * .8), 0, 1)[..., None]; r[y0:y1, x0:x1] = r[y0:y1, x0:x1] * (1 - m) + fill * m
    Image.fromarray(np.clip(np.rint(r), 0, 255).astype(np.uint8)).save(out)
retouch(F / "QV2-003_a3_4bh.png", F / "QV2-003_a3_4bh_r.png", [(484, 466, 514, 502), (556, 477, 568, 495)])
log = [json.loads(l) for l in open(F / "provenance.jsonl")]; P = {r["id"]: r for r in log}; man = {r["row"][4:]: r for r in json.load(open(OLD / "manifest.json"))}; out = []; kept = 0
for row, m in man.items():
    if row in R:
        p = F / R[row]["file"]; r = dict(P[p.stem.removesuffix("_r")]); base = r.get("base"); g = "klein9b" if "9B" in r["model"] else "mixed: 9B body, 4B head" if base else "klein4b"; r.update(sha256=T.sha(p), source=f"dataset/fix10/{p.name}", group=g, plan=m["plan"], note=R[row]["note"], replaces=dict(source=m["source"], sha256=m["sha256"]))
        if p.stem.endswith("_r"): r["retouch"] = "two fabric spots evened out, no model used"
        if g.startswith("mixed"): r["licence"] = "FLUX Non-Commercial v2.1 and PolyForm Noncommercial node (body), Apache 2.0 model (head)"
    else: p = OLD / f"QV2-{row}.png"; r = dict(m); assert T.sha(p) == m["sha256"]; kept += 1
    if row in C["open"]: r["note"] = C["open"][row]["note"]; r["status"] = "open"
    if row in C["relabel"]: r["plan"] = {**r["plan"], "e": "worried"}; r["note"] = "expression relabelled from surprised to worried"
    f = A / f"QV2-{row}.png"; shutil.copy(p, f); assert T.sha(f) == r["sha256"]; out.append(r)
assert len(out) == 40 and kept == 31 and len({r["sha256"] for r in out}) == 40
json.dump(out, open(A / "manifest.json", "w"), indent=1); (A / "SHA256SUMS").write_text("".join(f"{r['sha256']}  {r['row']}.png\n" for r in out))
print("KEPT", kept, "of them open", len(C["open"]), "REPLACED", len(R), dict(Counter(r["group"] for r in out))); n = defaultdict(list)
for r in log: n[r["row"][4:]].append(r["id"][8:])
for k, v in sorted(n.items()): print(k, len(v), v)
print("ATTEMPTS", len(log), dict(Counter(r["model"][-6:] for r in log)), "SECONDS", {m: round(sum(r["seconds"] for r in log if m in r["model"]), 1) for m in ("9B", "4B")}, "wall min", round((max(q.stat().st_mtime for q in F.glob("*_a*.png") if not q.stem.endswith("_r")) - int((T.Q / "fix_t0").read_text())) / 60, 1))
