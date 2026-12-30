#!/usr/bin/env python3
"""During training: preview sheet and face distances per round. Rows: frontal, laughing, full body, other woman without trigger.
Early stop rule (fixed before the run): stop when the mean distance of the three Qira previews is more than 0.05 worse than the best round in two rounds in a row, or when faces, skin or body visibly break down in two rounds in a row."""
import os
from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parents[3]; O = Path("/workspace/qira-wan02/output/qira_v2_wan22_pilot02"); F = cv2.FONT_HERSHEY_SIMPLEX
exec((R / "scripts/insta_v2/faces.py").read_text().split("\nref = ")[0])
_, mf, me, _, _ = face(next(Path("/workspace/hf/v2/hairstyle_references").glob("*original_wavy*.png"))); st = sorted({int(p.name.split("__")[1].split("_")[0]) for p in (O / "samples").glob("*__*_3.jpg")}); G = np.full((4 * 420, len(st) * 324, 3), 255, np.uint8); A = np.full((4 * 330, (len(st) + 1) * 260, 3), 255, np.uint8); best = 9
A[28:28 + 300, :255] = cv2.resize(mf, (255, 300)); cv2.putText(A, "V2 MASTER", (4, 20), F, .5, (0, 0, 190), 1, cv2.LINE_AA)
for c, s in enumerate(st):
    d = []
    for r in range(4):
        a, f, e, how, h = face(next((O / "samples").glob(f"*__{s:09d}_{r}.jpg"))); d.append(None if e is None else round(float(np.linalg.norm(e - me)), 3)); G[r * 420 + 20:r * 420 + 420, c * 324:c * 324 + 320] = cv2.resize(a, (320, 400), interpolation=cv2.INTER_AREA); cv2.putText(G, f"step {s}  {d[r]}", (c * 324 + 4, r * 420 + 15), F, .5, (0, 0, 0), 1, cv2.LINE_AA)
        if f is not None: A[r * 330 + 28:r * 330 + 328, (c + 1) * 260:(c + 1) * 260 + 255] = cv2.resize(f, (255, 300))
        cv2.putText(A, f"{s} {how} {d[r]}", ((c + 1) * 260 + 3, r * 330 + 20), F, .45, (0, 0, 0), 1, cv2.LINE_AA)
    q = [x for x in d[:3] if x is not None]; m = round(float(np.mean(q)), 3) if q else None; print("PREVIEW", s, "qira", d[:3], "mean", m, "| other woman", d[3], "| worse than best by", round(m - best, 3) if m and best < 9 else 0); best = min(best, m or 9) if s else best
D = O / "review"; D.mkdir(exist_ok=True); cv2.imwrite(str(D / "previews.jpg"), G, [1, 85]); cv2.imwrite(str(D / "preview_faces.jpg"), A, [1, 88])
