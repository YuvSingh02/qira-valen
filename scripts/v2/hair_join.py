#!/usr/bin/env python3
"""Join step for the hair-only edits, no model: original inner face (and, where possible, body and background away from the hair) go back in with soft edges;
stray strands of the old hair are removed. E5 = ponytail and shirt of attempt 1 with face and fringe of attempt 2. E3 = attempt 1, cleaned.
  hair_join.py            on the server   |   hair_join.py local DIR_ORIG_JSON DIR_EDITS     preview on WebP copies"""
import json, sys, hashlib
from pathlib import Path
import cv2, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt as edt
MASKS = json.loads((Path(__file__).resolve().parents[2] / "configs/v2_hair_edits_masks.json").read_text())
ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); rgb = lambda p: np.asarray(Image.open(p).convert("RGB")).astype(float)
def ras(cs, w, h): m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array(c, np.int32) for c in cs], 1); return m > 0
def nb(v, w, s): return gaussian_filter(v * w[..., None], (s, s, 0)) / np.maximum(gaussian_filter(w, s), 1e-3)[..., None]
def join(im, raw, M, body, edge=10.):
    h, w = im.shape[:2]; x0, y0, x1, y1 = M["box"] or (0, 0, w, h); r = im.copy(); r[y0:y1, x0:x1] = np.asarray(raw.convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(float); fw = M["face_w"]; core, near = ras(M["core"], w, h), ras(M["near"], w, h); wc = ss(edt(core) / (.09 * fw)); wb = np.zeros((h, w))
    if body: d = np.abs(gaussian_filter(im, (3, 3, 0)) - gaussian_filter(r, (3, 3, 0))).max(-1); same = cv2.morphologyEx(((d < 26) & ~near).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9))) > 0; wb = ss(edt(same) / (.10 * fw))
    if M["box"]: X, Y = np.arange(w)[None] * np.ones((h, 1)), np.arange(h)[:, None] * np.ones((1, w)); e = np.minimum.reduce([X - x0 if x0 else X * 0 + 9e3, x1 - 1 - X if x1 < w else X * 0 + 9e3, y1 - 1 - Y if y1 < h else X * 0 + 9e3]); wb = np.maximum(wb, 1 - ss(e / edge))
    a = np.maximum(wc, wb); D = nb(im - r, (a > .5) * 1., .06 * fw); r = r + np.clip(D, -14, 14) * ss(gaussian_filter((a > .5) * 1., .06 * fw) * 3)[..., None]
    return np.clip(np.rint(im * a[..., None] + r * (1 - a[..., None])), 0, 255).astype(np.uint8), wc >= 1
def strands(a, polys, th=7, grow=3):
    """removes thin leftover strands inside hand-drawn areas: only pixels browner or darker than their surroundings are filled"""
    f = a.astype(float); z = ras(polys, a.shape[1], a.shape[0]); bg = np.stack([cv2.medianBlur(a[..., i].copy(), 61) for i in range(3)], -1).astype(float); q = ((bg - f).max(-1) > th) | (((f[..., 0] - f[..., 2]) - (bg[..., 0] - bg[..., 2])) > th); m = cv2.dilate((q & z).astype(np.uint8), np.ones((2 * grow + 1,) * 2)); o = cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA).astype(float); n = np.random.default_rng(3).normal(0, 1.3, a.shape[:2]); o = o + (n * m)[..., None]; return np.where(m[..., None] > 0, np.clip(np.rint(o), 0, 255), a).astype(np.uint8)
E5 = [(432, 612), (395, 640), (330, 690), (150, 740), (150, 1024), (1024, 1024), (1024, 700), (912, 690), (908, 520), (885, 400), (830, 290), (760, 262), (706, 285), (700, 330), (700, 420), (688, 480), (655, 545), (600, 588), (520, 612)]
CLEAN = {"E3": [[(150, 80), (262, 80), (262, 125), (230, 190), (205, 245), (160, 245)], [(110, 270), (170, 270), (170, 360), (110, 360)], [(50, 490), (165, 490), (165, 680), (50, 680)], [(20, 845), (108, 845), (108, 905), (20, 905)], [(0, 640), (60, 640), (60, 840), (0, 840)]], "E2": [[(285, 240), (385, 240), (385, 560), (285, 560)], [(285, 560), (372, 560), (372, 760), (285, 760)]]}
def make(k, im, get):
    M = MASKS[k]
    if k == "E3":
        o = strands(get("E3_a1").astype(np.uint8), CLEAN[k], 5, 5); z = gaussian_filter(ras([[(0, 0), (250, 0), (240, 130), (205, 300), (180, 500), (165, 690), (0, 690)]], 1024, 1024) * 1., 9); hy = gaussian_filter(o.astype(float), (2.5, 16, 0)); n = np.random.default_rng(5).normal(0, 1.2, (1024, 1024)); z = np.where(ras([[(262, 0), (250, 130), (215, 300), (190, 500), (172, 700), (0, 700), (0, 0)]], 1024, 1024), z, 0) * ss((np.arange(1024)[None] - 95) / 30.); z = z * ras([[(95, 60), (262, 60), (172, 700), (95, 700)]], 1024, 1024); o = np.clip(np.rint(o * (1 - z[..., None]) + (hy + n[..., None]) * z[..., None]), 0, 255).astype(np.uint8); lk = edt(ras(M["lock"], im.shape[1], im.shape[0])) > 4; return o, lk
    o, lk = join(im, get(f"{k}_a2_r", True), M, k in ("E1", "E2", "E4", "E5"))
    if k == "E2": o = strands(strands(o, CLEAN[k][:1]), CLEAN[k][1:], 22, 2)
    if k == "E5": a1 = get("E5_a1"); h, w = o.shape[:2]; p = ras([E5], w, h); a = ss(.5 + (edt(p) - edt(~p)) / 14.) * (1 - np.clip(gaussian_filter(lk * 1., 1), 0, 1)); a[lk] = 0; o = np.clip(np.rint(o * (1 - a[..., None]) + a1 * a[..., None]), 0, 255).astype(np.uint8); o = strands(o, [[(880, 420), (1010, 420), (1010, 772), (985, 772), (950, 735), (915, 690)]])
    return o, lk
if __name__ == "__main__":
    if sys.argv[1:2] == ["local"]:
        S = json.loads(sys.argv[2]); E = Path(sys.argv[3])
        for k, p in S.items(): o, lk = make(k, rgb(p), lambda n, im=False: Image.open(E / f"{n}.webp") if im else rgb(E / f"{n}.webp")); Image.fromarray(o).save(E / f"{k}_final.webp", quality=95); d = np.abs(o - rgb(p)).max(-1); print(k, int((d[lk] > 0).sum()), round(float((d == 0).mean()), 2))
        sys.exit()
    import hair_edits as H
    R = {}; sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for k in MASKS:
        s = H.SRC[k](); im = rgb(s); o, lk = make(k, im, lambda n, i=False: Image.open(H.O / "tmp" / f"{n}.png") if i else rgb(H.O / f"{n}.png")); f = H.O / f"{k}_final.png"; Image.fromarray(o).save(f); d = np.abs(o - im).max(-1)
        R[k] = dict(source=s.name, source_sha256=sha(s), style=MASKS[k]["style"], fringe=MASKS[k]["fringe"], locked_face_px=int(lk.sum()), locked_face_changed_px=int((d[lk] > 0).sum()), unchanged_share=round(float((d == 0).mean()), 3), sha256=sha(f)); print(k, R[k]["locked_face_changed_px"], R[k]["unchanged_share"])
    (H.O / "final.json").write_text(json.dumps(R, indent=1)); print("JOIN_DONE")
