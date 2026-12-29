#!/usr/bin/env python3
"""Aligned face crops of every V2 test photo beside the approved V2 master and C5: moved, turned and scaled evenly only (eyes to mouth distance equal), never stretched. dlib distance to both masters, lower = closer."""
import json, os
from pathlib import Path
import cv2, dlib, numpy as np, face_recognition_models as M
W = Path("/workspace/insta_v2"); hog = dlib.get_frontal_face_detector(); cnn = dlib.cnn_face_detection_model_v1(M.cnn_face_detector_model_location()); sp5 = dlib.shape_predictor(M.pose_predictor_five_point_model_location()); sp = dlib.shape_predictor(M.pose_predictor_model_location()); rec = dlib.face_recognition_model_v1(M.face_recognition_model_location())
def face(p):
    a = cv2.imread(str(p)); g = cv2.cvtColor(a, cv2.COLOR_BGR2RGB); r = list(hog(g, 1)); how = "front"
    if not r: s = 900 / max(g.shape[:2]); b = cv2.resize(g, None, fx=s, fy=s); r = [dlib.rectangle(*[int(v / s) for v in (q.rect.left(), q.rect.top(), q.rect.right(), q.rect.bottom())]) for q in cnn(b, 1) if q.confidence > .5]; how = "turned"
    if not r: return a, None, None, "none", 0
    q = max(r, key=lambda q: q.area()); s = sp(g, q); L = np.array([(t.x, t.y) for t in s.parts()], float); e = L[36:48].mean(0); m = L[48:68].mean(0); el, er = L[36:42].mean(0), L[42:48].mean(0); k = np.hypot(*(m - e)); th = np.arctan2(*(er - el)[::-1]) if how == "front" else 0
    c, n = np.cos(-th), np.sin(-th); z = 105 / k; A = np.array([[c * z, -n * z, 0], [n * z, c * z, 0]]); A[:, 2] = np.array([170, 175]) - A[:, :2] @ e
    return a, cv2.warpAffine(a, A, (340, 400), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC, borderValue=(235, 235, 235)), np.array(rec.compute_face_descriptor(g, s, 5)), how, float(q.height())
ref = {"V2 master": next(Path("/workspace/hf/v2/hairstyle_references").glob("*original_wavy*.png")), "C5 master": next(Path("/workspace/hf/master").glob("*C5_final.png"))}; RF = {k: face(p) for k, p in ref.items()}; man = json.load(open(W / "manifest.json")); cells, out = [], []
for x in man:
    _, f, e, how, h = face(W / "png" / x["file"]); d = {k: round(float(np.linalg.norm(e - v[2])), 3) for k, v in RF.items()} if e is not None else {}; out.append(dict(id=x["id"], attempt=x["attempt"], how=how, face_px=round(h), **d, emb=None if e is None else e.round(4).tolist())); cells.append((f"{x['id']}{' RETRY' if x['attempt'] == 2 else ''} {how}", f, d.get("V2 master")))
json.dump(out, open(W / "faces.json", "w"))
def sheet(cs, name):
    n = 6; rows = -(-(len(cs) + 1) // n); Z = np.full((rows * 436, n * 346, 3), 255, np.uint8); al = [("V2 MASTER", RF["V2 master"][1], None)] + cs
    for i, (t, f, d) in enumerate(al):
        y, x = i // n * 436, i % n * 346
        if f is not None: Z[y + 32:y + 432, x:x + 340] = f
        cv2.putText(Z, t + ("" if d is None else f" {d:.2f}"), (x + 4, y + 23), cv2.FONT_HERSHEY_SIMPLEX, .62, (0, 0, 190) if d is None else (0, 0, 0), 1, cv2.LINE_AA)
    for q in range(92, 40, -3):
        cv2.imwrite(str(W / "sheets" / name), Z, [cv2.IMWRITE_JPEG_QUALITY, q])
        if os.path.getsize(W / "sheets" / name) < 540000: break
b = sorted(range(len(cells)), key=lambda i: (man[i]["post"], man[i]["shot"], man[i]["attempt"])); c = [cells[i] for i in b]; h = len(c) // 2 + (len(c) % 2); sheet([x for x in c if int(x[0][1:3]) <= 5], "faces_1.jpg"); sheet([x for x in c if int(x[0][1:3]) > 5], "faces_2.jpg")
fr = [r for r in out if r["how"] == "front"]; print("FACES", len(out), "front", len(fr), "none", sum(r["how"] == "none" for r in out), "| mean to V2 master (front)", round(float(np.mean([r["V2 master"] for r in fr])), 3), "C5", round(float(np.mean([r["C5 master"] for r in fr])), 3)); print(" ".join(f"{r['id']}{'r' if r['attempt'] == 2 else ''}:{r['how'][0]}{r.get('V2 master')}" for r in out))
