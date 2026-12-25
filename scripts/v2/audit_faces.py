#!/usr/bin/env python3
"""Identity audit: aligned face crops of the corrected 40 (047 included for the record), the approved references and the frozen V1 set. Existing files only, nothing generated or changed.
Alignment: RetinaFace that ships with Mick's face crop node gives eyes, nose, mouth corners; crop is moved, turned and scaled uniformly (never stretched) until the distance eyes to mouth is equal."""
import json, math, os, sys
from pathlib import Path
import numpy as np, torch
from PIL import Image
import pilot as T
sys.path.insert(0, "/workspace/acfs-env/ComfyUI/custom_nodes/ComfyUI-AutoCropFaces"); from Pytorch_Retinaface.pytorch_retinaface import Pytorch_RetinaFace
O = T.Q / "audit"; W, H, D, EY = 640, 800, 190, 330
def files():
    r = {"ref_master_front": T.body("front")}
    for k, p in zip("wavy straight tail bun wet".split(), (T.WAVY, T.STRAIGHT, T.TAIL, T.BUN, T.WET)): r["ref_hair_" + k] = p
    r |= {"ref_smile": T.SMILE, "ref_left34": T.L34, "ref_right34": T.R34, "ref_leftprofile": T.LP, "ref_rightprofile": T.RP}
    r |= {p.stem[4:]: p for p in sorted((T.Q / "dataset/accepted40_v2").glob("QV2-*.png"))}
    from huggingface_hub import snapshot_download
    v = Path(snapshot_download("yuvraj1205/qira-valen-private", allow_patterns="dataset/final_v2/images/*", local_dir=O / "v1")); return r | {"v1_" + p.stem[5:]: p for p in sorted((v / "dataset/final_v2/images").glob("*.png"))}
os.environ.pop("HF_HUB_OFFLINE", None); (O / "faces").mkdir(parents=True, exist_ok=True); net = Pytorch_RetinaFace(); out = {}
for k, p in files().items():
    im = Image.open(p).convert("RGB"); a = np.asarray(im)[..., ::-1].astype(np.float32).copy(); d = net.detect_faces(torch.from_numpy(a)); d = d[d[:, 4] > (.9 if (d[:, 4] > .9).any() else .5)]
    if not len(d): out[k] = None; print("NO FACE", k); continue
    b = d[np.argmax((d[:, 2] - d[:, 0]) * (d[:, 3] - d[:, 1]))]; L = b[5:15].reshape(5, 2); e, m = L[:2].mean(0), L[3:].mean(0); w = b[2] - b[0]; ed = np.linalg.norm(L[1] - L[0]); em = np.linalg.norm(m - e); yaw = (L[2, 0] - e[0]) / em
    roll = math.degrees(math.atan2(L[1, 1] - L[0, 1], L[1, 0] - L[0, 0])) if ed > .45 * em else 0; s = D / em; th = math.radians(roll); c, n = math.cos(th) / s, math.sin(th) / s; cx = (b[0] + b[2]) / 2; ax, ay = (e[0] * .5 + cx * .5), e[1]
    im.transform((W, H), Image.AFFINE, (c, -n, ax - c * W / 2 + n * EY, n, c, ay - n * W / 2 - c * EY), Image.BICUBIC, fillcolor=(228, 228, 226)).save(O / "faces" / f"{k}.png")
    out[k] = dict(size=im.size, score=round(float(b[4]), 3), eye_mouth_px=round(float(em), 1), enlarge=round(float(s), 2), roll=round(roll, 1), yaw=round(float(yaw), 2), eye_dist=round(float(ed / em), 3), nose_len=round(float((L[2, 1] - e[1]) / em), 3), mouth_w=round(float(np.linalg.norm(L[4] - L[3]) / em), 3), box_w=round(float(w / em), 3), landmarks=[[round(float(x), 1) for x in q] for q in L])
json.dump(out, open(O / "faces.json", "w"), indent=1); print("AUDIT_FACES", len(out), "faces", sum(v is not None for v in out.values()))
