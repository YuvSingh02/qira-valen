#!/usr/bin/env python3
"""Masked body edit of Q05. Edit chain = run_body_edit.py of the F05 project (imported, same graph, models and settings).
F05 lesson: with the original full-body image as reference the silhouette did not change (hips within 1.5 %).
Difference here: the reference/latent is Q05 with the body outline reshaped by fixed, documented amounts (smooth warp below the
hair line), so the reference anchoring holds the wanted shape. Klein then re-renders only the torso/hip mask.
Final = original pixels (exact copies) outside the warp and the mask.
  run_body_edit_q05.py --prep     warped references, masks, preview (no GPU)
  run_body_edit_q05.py            the 6 edits on the running ComfyUI, checks, sheets"""
import argparse, hashlib, json, shutil, sys, time, uuid
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import binary_dilation, binary_fill_holes, gaussian_filter, label, map_coordinates
ap = argparse.ArgumentParser(); ap.add_argument("--prep", action="store_true"); ap.add_argument("--source", default="/workspace/acfs")
ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI"); ap.add_argument("--config", default="configs/body_edit_round1.json")
ap.add_argument("--image", default="/workspace/qira-run/round1/result/images/Q05_s2612291.png"); ap.add_argument("--out", default=None); a = ap.parse_args()
sys.path.insert(0, a.source + "/scripts/generation"); import run_body_edit as F
cfg = json.load(open(a.config)); TAG = cfg.get("tag", "body_edit_round1"); O, C = Path(a.out or f"/workspace/qira-run/{TAG}"), Path(a.comfy)
for d in ("ref", "raw", "final", "sheets"): (O / d).mkdir(parents=True, exist_ok=True)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(a.image).startswith(cfg["source_sha256_prefix"]), "not the approved Q05 file"
src = np.asarray(Image.open(a.image).convert("RGB")); H, W = src.shape[:2]; assert (W, H) == (1088, 1440)
Y, X = np.mgrid[0:H, 0:W].astype(np.float64); yy = np.arange(H, dtype=float); CX = 540.0
ys = [0, 700, 760, 850, 930, 980, 1050, 1100, 1200, 1300, 1439]
left = np.interp(yy, ys, [345, 345, 345, 358, 362, 350, 318, 300, 285, 297, 308]); right = np.interp(yy, ys, [755, 755, 750, 737, 735, 728, 755, 770, 782, 772, 762])
ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
gate = ss((yy - 680) / 50)
wy = {"bust": np.exp(-((yy - 780) / 50) ** 2 / 1.4) * gate, "waist": np.exp(-((yy - 945) / 72) ** 2 / 1.4) * gate, "hip": ss((yy - 1000) / 190) * (1 - .15 * ss((yy - 1260) / 180))}


def field(v, x):
    r = np.abs(x - CX); s = np.sign(x - CX); L = x < CX
    e = np.where(L, (CX - left)[:, None], (right - CX)[:, None]); inner = r / e
    arm = np.where(L, 340., 325.); dec = np.where(L, 80., 110.)       # arms and hands move with the hip, then the wall absorbs it
    carry = np.where(r <= e, inner, 1 - ss((r - arm) / dec)); near = np.where(r <= e, inner, 1 - ss((r - e) / 60))
    part = np.where(r <= e, inner, (1 - .4 * ss((r - e) / 40)) * (1 - ss((r - arm) / dec)))
    return s * (v["hip"] * wy["hip"][:, None] * carry - v["waist"] * wy["waist"][:, None] * near + v["bust"] * wy["bust"][:, None] * part)


def warp(v):
    sx = X.copy()
    for _ in range(12): sx = X - field(v, sx)
    out = np.stack([map_coordinates(src[..., c].astype(float), [Y, sx], order=3, mode="nearest") for c in range(3)], -1)
    k = v["bust"] / 16.                                                # soft shading so flat fabric reads as volume
    g = lambda cx, cy, rx, ry: np.exp(-(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2))
    sh = sum(.055 * g(c, 755, 62, 42) - .10 * g(c, 852, 85, 24) for c in (452, 640)) - .05 * g(546, 790, 20, 60)
    out *= (1 + k * sh * gate[:, None])[..., None]
    moved = (np.abs(X - sx) > .02) | (np.abs(k * sh * gate[:, None]) > .002)
    return np.where(moved[..., None], np.clip(np.rint(out), 0, 255), src).astype(np.uint8), moved


def masks(v, ref):
    p = int(v["hip"]); m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); q = range(712, H, 6)
    dx = lambda y: v["hip"] * wy["hip"][y] - v["waist"] * wy["waist"][y] + v["bust"] * wy["bust"][y]
    d.polygon([(left[y] - dx(y) - 14, y) for y in q] + [(right[y] + dx(y) + 14, y) for y in reversed(q)], fill=255)
    d.rectangle((0, 1225, 322 - p, H), fill=0); d.rectangle((742 + p, 1225, W, H), fill=0)   # hands stay the original pixels, only shifted
    alpha = np.asarray(m.filter(ImageFilter.GaussianBlur(8))).astype(float) / 255; alpha[:690] = 0; alpha[alpha < .01] = 0
    if cfg.get("dark_leggings_in_source"):                             # outfit change: also cover the charcoal strips beside the hands
        q = ref.astype(float); dark = (q.mean(-1) < 82) & (q[..., 0] - q[..., 2] < 6); dark[:960] = False
        lab, _ = label(dark); leg = binary_fill_holes(lab == lab[1100, 480]); leg = binary_dilation(leg, iterations=3)
        alpha = np.maximum(alpha, gaussian_filter(leg.astype(float), 1.2)); alpha[:690] = 0; alpha[alpha < .01] = 0
        return Image.fromarray((binary_dilation(alpha > .05, iterations=16) * 255).astype(np.uint8)), alpha
    return m.filter(ImageFilter.MaxFilter(17)), alpha


try: font = ImageFont.load_default(size=30)
except TypeError: font = ImageFont.load_default()
def sheet(tiles, name, crop=None, tw=480, cols=4):
    ims = [(t, i.crop(crop) if crop else i) for t, i in tiles]; th = round(tw * ims[0][1].height / ims[0][1].width); rows = -(-len(ims) // cols)
    S = Image.new("RGB", (cols * tw, rows * (th + 44)), (20, 20, 20)); d = ImageDraw.Draw(S)
    for n, (t, i) in enumerate(ims): x, y = n % cols * tw, n // cols * (th + 44); d.text((x + 10, y + 5), t, fill=(255, 210, 0), font=font); S.paste(i.resize((tw, th), Image.LANCZOS), (x, y + 44))
    S.save(O / "sheets" / name, quality=92)


LAST = cfg["variations"][-1]["id"]; orig = Image.fromarray(src); refs, mv, al = {}, {}, {}; (C / "input/acfs").mkdir(parents=True, exist_ok=True)
for v in cfg["variations"]:
    i = v["id"]; w, mv[i] = warp(v); refs[i] = w; m, al[i] = masks(v, w)
    Image.fromarray(w).save(O / "ref" / f"{i}_reference.png"); m.save(O / "ref" / f"{i}_mask_edit.png")
    for n in ("reference", "mask_edit"): shutil.copy(O / "ref" / f"{i}_{n}.png", C / "input/acfs" / f"q05_{i}_{n}.png")
sheet([("ORIGINAL Q05", orig)] + [(f"{v['id']} reference", Image.fromarray(refs[v["id"]])) for v in cfg["variations"]], "references.jpg")
sheet([("mask, largest variation", Image.composite(Image.new("RGB", (W, H), (255, 0, 0)), Image.fromarray(refs[LAST]), Image.fromarray((al[LAST] * 115).astype(np.uint8))))], "mask_largest.jpg", cols=1)
if a.prep: print("PREP_OK"); sys.exit()

LV = {"subtle": "a softly curved natural hourglass figure with a slightly fuller natural bust, a gently defined waist and slightly wider rounded hips",
      "moderate": "a curvy natural hourglass figure with a fuller natural bust, a clearly defined waist and wider rounded hips balanced with her shoulders"}
PROMPT = ("Keep this exact woman and this exact photograph: her face, long dark wavy hair with bangs, skin tone, pose, camera angle and framing stay exactly as in the reference. "
          "Her body has {} exactly following the outline in the reference, healthy, realistic proportions and natural anatomy without exaggeration. "
          + cfg.get("outfit", "She wears the same fitted opaque oatmeal tank top tucked into the same high-waisted charcoal leggings, with natural fabric folds.") +
          " Same soft daylight from the window on the left, same plain grey wall. "
          "Photorealistic photograph, natural skin texture, true-to-life colour.")
base = "http://127.0.0.1:8388"; res = []


def span(im, y):                                                       # leggings width: longest dark run through the centre
    q = np.asarray(im).astype(float); med = np.median(q[1120:1200, 420:500], axis=(0, 1)); row = q[y - 2:y + 3].mean(0)
    g = row.mean(-1) < 85 if med.mean() < 85 else ((row[:, 1] - row[:, 0]) > .4 * (med[1] - med[0])); x = int(CX); lo = hi = x
    while lo > 0 and g[max(lo - 6, 0):lo].any(): lo -= 1
    while hi < W - 1 and g[hi + 1:hi + 7].any(): hi += 1
    return hi - lo


for v in cfg["variations"]:
    i = v["id"]; p = F.api_prompt(W, H, cfg["noise_seed"], f"qira/{TAG}/{i}")
    p["3"]["inputs"]["image"] = f"acfs/q05_{i}_reference.png"; p["8"]["inputs"]["text"] = PROMPT.format(LV[v["level"]]); p["15"]["inputs"]["image"] = f"acfs/q05_{i}_mask_edit.png"
    for n in ("19", "20", "21"): p.pop(n)                              # paste-back is done below, with exact pixel copies
    t = time.time(); pid = F.post(base + "/prompt", {"prompt": p, "client_id": str(uuid.uuid4())})["prompt_id"]
    while True:
        h = F.get(f"{base}/history/{pid}")
        if pid in h and h[pid].get("status", {}).get("completed") is not None: break
        time.sleep(1)
    assert h[pid]["status"]["status_str"] == "success", str(h[pid]["status"])[:1500]
    o = h[pid]["outputs"]["22"]["images"][0]; raw = O / "raw" / f"{i}_raw.png"; shutil.copy(C / "output" / o["subfolder"] / o["filename"], raw)
    (O / "raw" / f"{i}_job.json").write_text(json.dumps(p, indent=1)); A = al[i][..., None]
    fin = np.where(A > 0, np.rint(np.asarray(Image.open(raw).convert("RGB")) * A + refs[i] * (1 - A)), refs[i]).astype(np.uint8)
    f = O / "final" / f"Q05_{i}_{v['level']}.png"; Image.fromarray(fin).save(f); back = np.asarray(Image.open(f)); im = Image.fromarray(back)
    keep = ~(mv[i] | (al[i] > 0)); D = np.abs(back.astype(int) - src).max(-1)
    r = {**v, "seconds": round(time.time() - t, 1), "sha256": sha(f), "unchanged_region_pct": round(100 * keep.mean(), 1), "max_diff_unchanged_region": int(D[keep].max()),
         "head_hair_y0_680_max_diff": int(D[:680].max()), "waistband_px": span(im, 1000), "hip_px": span(im, 1190)}
    res.append(r); print(r, flush=True)
o0 = {"waistband_px": span(orig, 1000), "hip_px": span(orig, 1190)}; print("original", o0)
T = [("0  ORIGINAL Q05", orig)] + [(f"{n}  {v['id']} {v['level']}", Image.open(O / "final" / f"Q05_{v['id']}_{v['level']}.png")) for n, v in enumerate(cfg["variations"], 1)]
sheet(T, "comparison_full.jpg"); sheet(T, "comparison_body.jpg", (170, 640, 900, 1440)); sheet(T, "comparison_faces.jpg", (320, 20, 800, 680))
json.dump({"prompt": PROMPT, "levels": LV, "noise_seed": cfg["noise_seed"], "original": o0, "results": res}, open(O / "manifest.json", "w"), indent=1)
print("BODY_EDIT_Q05_OK" if all(r["max_diff_unchanged_region"] == 0 and r["head_hair_y0_680_max_diff"] == 0 for r in res) else "CHECK_FAIL", len(res))
