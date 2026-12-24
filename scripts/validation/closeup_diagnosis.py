#!/usr/bin/env python3
"""Diagnosis of the CLOSE-FRONT pass: what the references contain and how skin detail compares. No diffusion sampling is run;
the only ComfyUI job is Mick's own crop + resize (nodes #537, #562) on the master, to see the face reference he feeds in."""
import json, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
R = Path("/workspace/qira-run"); O = R / "dataset/closefront_diagnosis"; O.mkdir(parents=True, exist_ok=True); C = Path("/workspace/acfs-env/ComfyUI")
M = R / "master/master_QIRA_C5_final.png"; CF = R / "dataset/closefront_seeds"; B1 = R / "dataset/batch1/images"
S = json.load(open(R / "dataset/batch1/run/prompt_sent_by_editor.json"))["prompt"]
def chain(k, d=0):
    print("  " * d + k, S[k]["class_type"], {a: b for a, b in S[k]["inputs"].items() if not isinstance(b, list)})
for k in ("535", "537", "562", "664", "824", "827", "2903", "2708"): chain(k)
print("IdentityGuidance latent comes from:", S[S["824"]["inputs"]["identity_latent"][0]]["inputs"]["pixels"], "| CLOSE-FRONT uses model:", S["2651:639"]["inputs"]["model"])
print("scheduler", S["2651:642"]["inputs"], "refs:", [S[k]["inputs"].get("pixels") for k in S if k.startswith("2651:") and S[k]["class_type"] == "VAEEncode"])
keep, todo = {}, ["562"]
while todo:
    k = todo.pop(); keep[k] = S[k]; todo += [b[0] for b in S[k]["inputs"].values() if isinstance(b, list) and b[0] in S and b[0] not in keep]
j = {**keep, "a": {"class_type": "SaveImage", "inputs": {"images": ["537", 0], "filename_prefix": "qira/diag/crop"}}, "b": {"class_type": "SaveImage", "inputs": {"images": ["562", 0], "filename_prefix": "qira/diag/face512"}}}
h = P.run("http://127.0.0.1:8388", j); print(sorted(keep), h["status"].get("status_str"), [k for k in h["outputs"]]); g = lambda k: C / "output" / h["outputs"][k]["images"][0]["subfolder"] / h["outputs"][k]["images"][0]["filename"]
crop, f512 = Image.open(g("a")).convert("RGB"), Image.open(g("b")).convert("RGB"); shutil.copy(g("a"), O / "input_face_crop_native.png"); shutil.copy(g("b"), O / "input_face_as_fed.png")
m = Image.open(M).convert("RGB"); print("master", m.size, "| face crop native", crop.size, "-> fed at", f512.size, "enlargement x", round(f512.width / crop.width, 2))
def eyes(p): return None
# face width by skin row at mid-face: hair-to-hair width of skin-coloured pixels in the crop and in the close-ups
def fw(i):
    a = np.asarray(i.convert("RGB")).astype(float); s = (a[..., 0] > 95) & (a[..., 0] > a[..., 2] + 12); H, W = s.shape; best = 0
    for y in range(int(H * .3), int(H * .7), max(1, H // 60)):
        x = np.where(s[y])[0]; x = x[(x > W * .12) & (x < W * .88)]; best = max(best, x.max() - x.min() if len(x) else 0)
    return int(best)
cf = Image.open(B1 / "CLOSE-FRONT.png").convert("RGB"); a, b = fw(crop), fw(cf); print("face width px: master", a, "| close-up", b, "| real pixels must be enlarged x", round(b / a, 1))
def band(i):                                             # mottling = freckle-to-blotch scale contrast on the two cheeks, same face scale
    i = i.convert("L").resize((512, 512), Image.LANCZOS); z = np.asarray(i).astype(float); d = gaussian_filter(z, 1.5) - gaussian_filter(z, 7)
    return [round(float(d[y:y + 70, x:x + 70].std()), 2) for x, y in ((150, 280), (300, 280))]
faces = {"MASTER": CF / "faces/MASTER.png", "batch1 seed": CF / "faces/BATCH1.png", **{f"CF{n}": CF / f"faces/CF{n}.png" for n in range(1, 9)}}
for k, p in faces.items(): print("cheek mottling", k, band(Image.open(p)))
o = np.asarray(m.resize((1024, 1024), Image.BILINEAR)).astype(float); q = np.asarray(cf).astype(float)
F = ImageFont.load_default(size=30); T = [("1 master (what the full reference is)", m.resize((774, 1024))), ("2 same master as IdentityGuidance sees it: squashed to 1:1", Image.fromarray(o.astype(np.uint8))), ("3 laid over the close-up it pulls on", Image.fromarray((.5 * o + .5 * q).astype(np.uint8))), ("4 Mick's face reference (416 px crop, fed at 1024)", f512.resize((1024, 1024), Image.LANCZOS)), ("5 batch 1 CLOSE-FRONT result", cf)]
w = 700; X = Image.new("RGB", (w * 3, 2 * (w + 44)), (16, 16, 16)); D = ImageDraw.Draw(X)
for n, (t, i) in enumerate(T): x, y = n % 3 * w, n // 3 * (w + 44); D.text((x + 8, y + 6), t, fill=(255, 210, 0), font=ImageFont.load_default(size=24)); i = i.resize((round(i.width * w / i.height), w)); X.paste(i, (x + (w - i.width) // 2, y + 44))
X.save(O / "diagnosis.jpg", quality=92); print("DIAG_OK")
