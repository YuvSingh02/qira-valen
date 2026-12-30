#!/usr/bin/env python3
"""Pilot 01 review: preview grid, aligned faces beside the approved V2 master (dlib distance, lower = closer), loss per 250 steps, checkpoint checks. Run with the dlib environment."""
import json, re, struct
from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parents[2]; O = Path("/workspace/qira-wan/output/qira_v2_wan22_pilot01"); D = O / "review"; D.mkdir(exist_ok=True); F = cv2.FONT_HERSHEY_SIMPLEX
exec((R / "scripts/insta_v2/faces.py").read_text().split("\nref = ")[0])
_, mf, me, _, _ = face(next(Path("/workspace/hf/v2/hairstyle_references").glob("*original_wavy*.png"))); st = [0, 250, 500, 750, 1000]; res = {}; G = np.full((2 * 676, 5 * 516, 3), 255, np.uint8); A = np.full((2 * 436, 6 * 346, 3), 255, np.uint8)
for r in (0, 1):
    A[r * 436 + 32:r * 436 + 432, :340] = mf; cv2.putText(A, "V2 MASTER", (4, r * 436 + 23), F, .62, (0, 0, 190), 1, cv2.LINE_AA)
    for c, s in enumerate(st):
        p = next((O / "samples").glob(f"*__{s:09d}_{r}.jpg")); a, f, e, how, h = face(p); d = None if e is None else round(float(np.linalg.norm(e - me)), 3); res[f"p{r}_{s}"] = [how, d]
        G[r * 676 + 32:r * 676 + 672, c * 516:c * 516 + 512] = cv2.resize(a, (512, 640)); cv2.putText(G, f"step {s}" + (" (no LoRA effect)" if s == 0 else ""), (c * 516 + 4, r * 676 + 24), F, .75, (0, 0, 0), 2, cv2.LINE_AA)
        if f is not None: A[r * 436 + 32:r * 436 + 432, (c + 1) * 346:(c + 1) * 346 + 340] = f
        cv2.putText(A, f"step {s} {how} {d}", ((c + 1) * 346 + 4, r * 436 + 23), F, .58, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(D / "previews.jpg"), G, [1, 88]); cv2.imwrite(str(D / "faces_vs_master.jpg"), A, [1, 90])
L = {int(a): float(b) for a, b in re.findall(r"\| (\d+)/1000 \[[^\]]*loss: ([\d.e+-]+)", Path("/workspace/qira-wan/pilot01.log").read_text(errors="ignore"))}; k = sorted(L)
loss = {f"{a}-{a + 250}": round(float(np.mean([L[i] for i in k if a < i <= a + 250])), 4) for a in range(0, 1000, 250)}
def info(p):
    b = open(p, "rb"); n = struct.unpack("<Q", b.read(8))[0]; h = json.loads(b.read(n)); h.pop("__metadata__", None); raw = b.read(); bad = 0; nz = 0
    for t in h.values():
        assert t["dtype"] == "F16"; x = np.frombuffer(raw[t["data_offsets"][0]:t["data_offsets"][1]], np.float16); bad += int((~np.isfinite(x)).sum()); nz += bool(np.any(x))
    return dict(tensors=len(h), nonzero=nz, nonfinite=bad)
out = dict(faces=res, loss=loss, finite=all(np.isfinite(v) for v in L.values()), steps_logged=len(L), ckpt={p.name: info(p) for p in sorted(O.glob("*.safetensors"))}); json.dump(out, open(D / "review.json", "w"), indent=1); print("REVIEW_OK", json.dumps(out))
