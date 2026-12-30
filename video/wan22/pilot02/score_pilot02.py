#!/usr/bin/env python3
"""Overfitting test, faces, sheets and table (dlib environment, after score_copy.py). Rules fixed on 2026-12-30, before Pilot 02 was trained, from the base and Pilot 01 results.
identity5: mean distance to the approved V2 master of I1, I2, I3, F1, P1, lower = closer. Base WAN with the same words 0.53, Pilot 01 0.45. Goal 0.42 or less.
leak_L1: distance to the master of another woman, prompted without the trigger. Base 0.70, Pilot 01 0.61. Below 0.55 = Qira leaks into other people, reject.
copy_qira: mean DINOv2 similarity to the closest training photo over the six Qira pictures. Base 0.45, Pilot 01 0.53. Above 0.65, or any single picture above 0.85, = look for copied photos by eye.
skin: weak measure, it reacts to light and focus. Skin is judged by eye.
Choice: the earliest step that reaches the goal and is not rejected; a later step only if identity5 is better by 0.03 or more. P1, P2, L1, L2 must still follow the prompt by eye."""
import json, os
from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parents[3]; W = Path("/workspace/wan02_eval"); O = W / "out"; F = cv2.FONT_HERSHEY_SIMPLEX
exec((R / "scripts/insta_v2/faces.py").read_text().split("\nref = ")[0]); W = Path("/workspace/wan02_eval"); D = W / "review"; D.mkdir(exist_ok=True)
_, mf, me, _, _ = face(next(Path("/workspace/hf/v2/hairstyle_references").glob("*original_wavy*.png"))); C = json.load(open(W / "copy.json")); names = ["I1_frontal", "I2_laughing", "I3_serious", "F1_full_body", "P1_new_outfit", "P2_new_hair", "L1_other_woman", "L2_man"]
tags = sorted({p.name.split("__")[1] for p in O.glob("*__*")}, key=lambda t: {"base": -2, "p01": -1}.get(t, int(t) if t.isdigit() else 0))
def skin(f):      # aligned 340 x 400 face, area between eyes and mouth
    g = cv2.cvtColor(f[190:260, 95:245], cv2.COLOR_BGR2GRAY).astype(np.float32); return float((g - cv2.GaussianBlur(g, (0, 0), 2)).std())
S0 = skin(mf); T = {}; G = np.full((len(tags) * 350, 8 * 262 + 90, 3), 255, np.uint8); A = np.full((len(tags) * 316, 8 * 256, 3), 255, np.uint8)
for r, t in enumerate(tags):
    v = {}; cv2.putText(G, t, (4, r * 350 + 170), F, .8, (0, 0, 190), 2, cv2.LINE_AA); A[r * 316 + 28:r * 316 + 312, :241] = cv2.resize(mf, (241, 284)); cv2.putText(A, "V2 MASTER", (4, r * 316 + 20), F, .55, (0, 0, 190), 1, cv2.LINE_AA)
    for c, n in enumerate(names):
        q = O / f"{n}__{t}"
        if not q.exists(): continue
        a, f, e, how, h = face(next(q.glob("*.png"))); v[n] = dict(distance=None if e is None else round(float(np.linalg.norm(e - me)), 3), view=how, skin=None if f is None else round(skin(f) / S0, 2), copy=C["pictures"][q.name]); G[r * 350 + 24:r * 350 + 344, 90 + c * 262:90 + c * 262 + 256] = cv2.resize(a, (256, 320), interpolation=cv2.INTER_AREA); cv2.putText(G, f"{n} {v[n]['distance']}", (92 + c * 262, r * 350 + 18), F, .45, (0, 0, 0), 1, cv2.LINE_AA)
        if f is not None and c < 7: x = (c + 1) * 256; A[r * 316 + 28:r * 316 + 312, x:x + 241] = cv2.resize(f, (241, 284)); cv2.putText(A, f"{t} {n} {v[n]['distance']}", (x + 2, r * 316 + 20), F, .42, (0, 0, 0), 1, cv2.LINE_AA)
    m = lambda k, ns: round(float(np.mean([v[n][k] if k != "copy" else v[n][k][0] for n in ns])), 3); I = names[:3]; T[t] = dict(identity5=m("distance", names[:5]), identity=m("distance", I), skin=m("skin", I), copy_qira=m("copy", names[:6]), copy_max=max(v[n]["copy"][0] for n in names[:6]), leak_L1=v["L1_other_woman"]["distance"], copy_others=m("copy", names[6:]), per_picture=v)
def save(Z, n):
    for q in range(92, 40, -3):
        cv2.imwrite(str(D / n), Z, [1, q])
        if os.path.getsize(D / n) < 545000: return
save(G, "grid.jpg"); save(A, "faces.jpg"); json.dump(T, open(D / "score.json", "w"), indent=1); print("SCORE_OK")
for t, x in T.items(): print(t, {k: y for k, y in x.items() if k != "per_picture"})
