#!/usr/bin/env python3
"""Face distance (dlib, 128 numbers per face; lower = more alike) of all 88 images to two approved references: V1's C5 master and V2's wavy master, and body widths from the black one-piece.
Results go to measurements.json only; nothing about V1 or V2 is printed, so blind scoring stays blind."""
import json, sys
from pathlib import Path
import cv2, dlib, numpy as np, face_recognition_models as M
W = Path("/workspace/v1v2"); hog = dlib.get_frontal_face_detector(); cnn = dlib.cnn_face_detection_model_v1(M.cnn_face_detector_model_location()); sp = dlib.shape_predictor(M.pose_predictor_model_location()); rec = dlib.face_recognition_model_v1(M.face_recognition_model_location())
def faces(p):
    a = cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB); s = 1100 / max(a.shape[:2]); a = cv2.resize(a, None, fx=s, fy=s) if s < 1 else a; r, how = list(hog(a, 1)), "hog"
    if not r: r, how = [x.rect for x in cnn(a, 0) if x.confidence > .6], "cnn"
    return [dict(x=int(q.center().x), h=int(q.height()), how=how, e=np.array(rec.compute_face_descriptor(a, sp(a, q), 5))) for q in sorted(r, key=lambda q: -q.area())]
def body(p):
    a = cv2.imread(str(p)); k = ((a.max(2) < 62) * 255).astype(np.uint8); k = cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); n, l, s, _ = cv2.connectedComponentsWithStats(k); c = [i for i in range(1, n) if s[i, 4] > 4000 and s[i, 1] > .15 * a.shape[0]]
    if not c: return None
    i = max(c, key=lambda i: s[i, 4]); y0, H = s[i, 1], s[i, 3]; w = np.array([np.ptp(np.flatnonzero(l[y] == i)) + 1 if (l[y] == i).any() else 0 for y in range(y0, y0 + H)], float); w = np.convolve(w, np.ones(7) / 7, "same")
    f = lambda u, v, g: float(g(w[int(u * H):int(v * H)])); return dict(height=int(H), bust=f(.12, .4, np.max), waist=f(.35, .65, np.min), hip=f(.6, .92, np.max))
ref = {k: faces(p)[0]["e"] for k, p in (("C5", next(Path("/workspace/hf/master").glob("*C5_final.png"))), ("V2wavy", next(Path("/workspace/hf/v2/hairstyle_references").rglob("*original_wavy*.png"))))}
out = []
for m in json.load(open(W / "manifest.json")):
    f = faces(W / "png" / m["file"]); m["faces"] = [dict(x=q["x"], h=q["h"], how=q["how"], **{k: round(float(np.linalg.norm(q["e"] - v)), 3) for k, v in ref.items()}) for q in f]; m["emb"] = [q["e"].round(4).tolist() for q in f[:1]]
    if m["id"] == "17_body_front": m["body"] = body(W / "png" / m["file"])
    out.append(m)
json.dump(dict(refs_apart=round(float(np.linalg.norm(ref["C5"] - ref["V2wavy"])), 3), rows=out), open(W / "measurements.json", "w")); print("MEASURED", len(out), "no face found in", sum(not m["faces"] for m in out))
