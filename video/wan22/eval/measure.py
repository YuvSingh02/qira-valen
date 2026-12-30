#!/usr/bin/env python3
"""Checkpoint test, measuring and sheets. Same aligned faces and dlib distance to the approved V2 master as every earlier Qira test (lower = closer).
Videos: distance in every 4th frame where a face is found; identity drift = distance of each frame's face to the clip's own first face; brightness jump and frame change are plain differences between neighbouring frames, so they include normal movement: compare the two checkpoints only. Run with the dlib environment."""
import json, os
from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parents[3]; W = Path("/workspace/wan_eval"); O = W / "out"; D = W / "review"; D.mkdir(exist_ok=True); F = cv2.FONT_HERSHEY_SIMPLEX; CK = ("0750", "1000")
exec((R / "scripts/insta_v2/faces.py").read_text().split("\nref = ")[0]); W = Path("/workspace/wan_eval")
_, mf, me, _, _ = face(next(Path("/workspace/hf/v2/hairstyle_references").glob("*original_wavy*.png"))); dist = lambda e, r=me: None if e is None else round(float(np.linalg.norm(e - r)), 3); res = dict(stills={}, videos={})
def save(Z, n):
    for q in range(94, 40, -3):
        cv2.imwrite(str(D / n), Z, [1, q])
        if os.path.getsize(D / n) < 545000: return
def put(Z, t, x, y, c=(0, 0, 0)): cv2.putText(Z, t, (x + 4, y + 23), F, .6, c, 1, cv2.LINE_AA)
S = sorted({p.name.rsplit("_step", 1)[0] for p in O.glob("S*")}); G = np.full((2 * 512, 6 * 390, 3), 255, np.uint8); A = np.full((2 * 436, 7 * 346, 3), 255, np.uint8)
for r, ck in enumerate(CK):
    A[r * 436 + 32:r * 436 + 432, :340] = mf; put(A, "APPROVED V2 MASTER", 0, r * 436, (0, 0, 190))
    for c, s in enumerate(S):
        a, f, e, how, h = face(next((O / f"{s}_step{ck}").glob("*.png"))); d = dist(e); res["stills"][f"{s}_step{ck}"] = dict(view=how, face_px=round(h), distance=d)
        G[r * 512 + 30:r * 512 + 510, c * 390:c * 390 + 384] = cv2.resize(a, (384, 480), interpolation=cv2.INTER_AREA); put(G, f"step {int(ck)}  {s[3:]}", c * 390, r * 512)
        if f is not None: A[r * 436 + 32:r * 436 + 432, (c + 1) * 346:(c + 1) * 346 + 340] = f
        put(A, f"{int(ck)} {s[3:]} {d}", (c + 1) * 346, r * 436)
save(G, "stills.jpg"); save(A, "stills_faces.jpg")
for v in sorted({p.name.rsplit("_step", 1)[0] for p in O.glob("V*")}):
    G = np.full((2 * 380, 9 * 284, 3), 255, np.uint8); A = np.full((2 * 436, 8 * 346, 3), 255, np.uint8)
    for r, ck in enumerate(CK):
        fr = sorted((O / f"{v}_step{ck}").glob("*.png")); I = [cv2.imread(str(p)) for p in fr]; g = [cv2.cvtColor(cv2.resize(i, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) for i in I]; sh = np.array([cv2.Laplacian(x, cv2.CV_32F).var() for x in g]); br = np.array([x.mean() for x in g]); T = []
        for k in range(0, len(fr), 4):
            _, f, e, how, h = face(fr[k]); T.append((k, how, round(h), dist(e), f, e))
        ok = [t for t in T if t[5] is not None]; fi = [t for t in ok if t[1] == "front"]; base = ok[0][5] if ok else None
        res["videos"][f"{v}_step{ck}"] = dict(frames=len(fr), checked=len(T), face_found=len(ok), front=len(fi), mean_distance_front=round(float(np.mean([t[3] for t in fi])), 3) if fi else None, worst_front=max([t[3] for t in fi], default=None), best_front=min([t[3] for t in fi], default=None), own_drift_front_max=max([dist(t[5], base) for t in fi], default=None), own_drift_last=dist(ok[-1][5], base) if ok else None, brightness_jump_max=round(float(np.abs(np.diff(br)).max()), 2), sharpness_min_over_max=round(float(sh.min() / sh.max()), 2), frame_change_mean=round(float(np.mean([np.abs(b - a).mean() for a, b in zip(g, g[1:])])), 2), frame_change_max=round(float(np.max([np.abs(b - a).mean() for a, b in zip(g, g[1:])])), 2), per_frame=[t[:4] for t in T])
        for c in range(9): k = c * 10; G[r * 380 + 30:r * 380 + 380, c * 284:c * 284 + 280] = cv2.resize(I[min(k, len(I) - 1)], (280, 350), interpolation=cv2.INTER_AREA); put(G, f"step {int(ck)}  frame {k}", c * 284, r * 380)
        A[r * 436 + 32:r * 436 + 432, :340] = mf; put(A, "APPROVED V2 MASTER", 0, r * 436, (0, 0, 190))
        for c, k in enumerate(np.linspace(0, len(ok) - 1, 7).round().astype(int) if ok else []): t = ok[k]; A[r * 436 + 32:r * 436 + 432, (c + 1) * 346:(c + 1) * 346 + 340] = t[4]; put(A, f"{int(ck)} f{t[0]} {t[1]} {t[3]}", (c + 1) * 346, r * 436)
    save(G, f"{v}_frames.jpg"); save(A, f"{v}_faces.jpg")
json.dump(res, open(D / "measure.json", "w"), indent=1); print("MEASURE_OK")
for k, x in res["stills"].items(): print(k, x)
for k, x in res["videos"].items(): print(k, {a: b for a, b in x.items() if a != "per_frame"}); print("  ", x["per_frame"])
