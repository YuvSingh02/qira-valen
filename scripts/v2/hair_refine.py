#!/usr/bin/env python3
"""Refine the approved hairstyle references. Locked face, forehead shape and body never change; the wavy master is not opened for writing.
  hair_refine.py temple|styles|final FRONT PLATE HAIRDIR OUT [picks]"""
import sys, json, hashlib
from pathlib import Path
_a = sys.argv[:]; sys.argv = [_a[0], "none", _a[2], _a[3], _a[4]]
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_dilation, binary_erosion, binary_closing, distance_transform_edt as edt, gaussian_filter
import hair_test as T, masters as M
from masters import rgb, lum, over, poly, person, png, ss, X, Y, W, H
cmd, HD, O = _a[1], Path(_a[4]), Path(_a[5]); O.mkdir(parents=True, exist_ok=True); F, P, PROT, FORE, HC = T.F, T.P, T.PROT, T.FORE, T.HC; BOX, SIZE = T.BOX, T.SIZE
NAME = {2: "2_straight_middle_part", 3: "3_high_ponytail", 4: "4_messy_bun", 5: "5_wet_slicked_back"}
def src(n):
    p = HD / "final" / f"QIRA_V2_hair_{NAME[n]}.png"; return rgb(p if p.exists() else p.with_suffix(".webp"))
FACE = poly(T.FACE, .1) > .5; soft = lambda m, s=1.5: gaussian_filter(np.asarray(m, float), s)
SKINREF = T.nb(F, (PROT & (Y > 240)).astype(float), 4)
# ---- shared repairs
TL = [(528, 178), (556, 178), (562, 206), (572, 214), (560, 224), (548, 236), (538, 249), (530, 262), (520, 262), (519, 236), (521, 205)]; TR = [(662, 215), (676, 216), (690, 228), (694, 244), (688, 250), (680, 236), (668, 226)]
def temple_guide(a):
    """even skin at both temples, tapered brow ends, a few baby hairs along the approved hairline"""
    ok = ((a[..., 0] - a[..., 2] > 34) & (lum(a) > 112) & (Y > 165) & (Y < 300) & ~((X > 519) & (X < 560) & (Y > 200) & (Y < 262)) & (X > 512) & (X < 712)); ok = binary_erosion(ok, iterations=2).astype(float); sk = T.nb(a, ok, 16)
    zl = poly(TL, 2.5) * (1 - soft(PROT, 1)); z = np.maximum(zl, poly(TR, 2.0) * (1 - soft(PROT, 1))); hair = soft((lum(gaussian_filter(a, (1, 1, 0))) < 82) & ((X < 531) | (X > 694)), 1.2); g = over(a, zl * (1 - hair), sk + (a - gaussian_filter(a, (2, 2, 0))) * .5); br = np.array([84., 62., 50.])
    for pts, w0 in (([(560, 222.5), (553, 226), (546, 231.5), (538, 240)], 6.4),):
        im = np.zeros((H, W)); 
        for i in range(60):
            t = i / 59 * (len(pts) - 1); j = min(int(t), len(pts) - 2); u = t - j; x, y = [pts[j][k] * (1 - u) + pts[j + 1][k] * u for k in (0, 1)]; w = w0 * (1 - i / 62) ** .8 * .55; im = np.maximum(im, np.exp(-(((X - x) / 1.6) ** 2 + ((Y - y) / max(w, .5)) ** 2)))
        g = over(g, im * .72 * (1 - PROT), br)
    return g, z
def jaw(a):
    """clean antialiased jaw edge outside the locked pixels"""
    d = edt(~FACE); band = (Y > 300) & (Y < 380) & (d < 6) & ~PROT; far = ((d > 7) & (d < 16)).astype(float); left, right = (X < 613), (X >= 613); bg = np.where(left[..., None], T.nb(a, far * left, 3.5), T.nb(a, far * right, 3.5)); al = np.clip(1.5 - d / 1.5, 0, 1); al = np.where(FACE, 1, al); v = SKINREF * al[..., None] + bg * (1 - al[..., None]); w = soft(band, .7) * band; return over(a, w, v)
SUIT = (F[..., 2] - F[..., 0] > 60) & (Y > 640) & (Y < 800)
def straps(a):
    s = (a[..., 2] - a[..., 0] > 40) & (Y > 440) & (Y < 652); s &= np.abs(a - F).max(-1) > 0; w = soft(s, 1.0) * binary_dilation(s, iterations=1) * (np.abs(a - F).max(-1) > 0); l = lum(a); k = float(lum(F)[SUIT & (Y < 730)].mean() / l[s].mean()) if s.sum() > 50 else 1; x = np.clip(l * min(k, 1.0), 5, 200); L = lum(F)[SUIT]; V = F[SUIT]; mid, col = [], []
    for p in range(30, 120, 10):
        q = (L >= p) & (L < p + 10)
        if q.sum() > 80: mid.append(p + 5); c = V[q].mean(0); col.append(c / (c @ [.299, .587, .114]))
    return over(a, w, x[..., None] * np.stack([np.interp(x, mid, np.array(col)[:, i]) for i in range(3)], -1)), k
def grain(a, m, s): n = np.random.default_rng(s).normal(0, 1, (H, W)); n = gaussian_filter(n, .55); n -= gaussian_filter(n, 1.2); return a + (n / n.std() * 1.7 * m)[..., None]
def lockback(a, b, m): r = np.where((m > 0)[..., None], a, b); r[PROT] = F[PROT]; return r
if __name__ == "__main__" and cmd == "temple":
    B = src(3); g, z = temple_guide(B); hairband = np.maximum(poly([(516, 150), (545, 138), (556, 160), (540, 190), (536, 262), (514, 262)], 3), poly([(690, 150), (712, 160), (712, 262), (694, 262), (688, 200), (676, 165)], 3)); m = np.maximum(z, hairband * .999) * (1 - soft(PROT, 1)); m[PROT] = 0; png(g, O / "g_temple.png"); png(m * 255., O / "m_temple.png"); bx = (500, 128, 726, 320); ps = [O / "g_temple.png"]
    pr = "Extreme close-up photograph of a 25 year old woman's forehead, temples and eyes, hair pulled back. Keep everything as it is. Even natural skin with real pores at both temples, softly tapered natural dark brown eyebrow ends, a few fine soft baby hairs along the natural hairline, no smudge, no bangs. Soft daylight from the left. Photorealistic, true-to-life colour."
    for i, (sd, t) in enumerate(((2613401, .72), (2613402, .82), (2613403, .88), (2613404, .92), (2613405, .95))):
        p = O / f"temple_{'abcde'[i]}.png"; M.crop_gen(p, B, g, m, bx, [], pr, sd, t, (1136, 960)); T.S0 = B; r = T.membrane(rgb(p), m); r = lockback(grain(r, m, 4), B, m); png(r, p); ps.append(p)
    S = Image.new("RGB", (3 * 760, 2 * 652)); [S.paste(Image.open(q).crop(bx).resize((754, 641), Image.LANCZOS), (i % 3 * 760, i // 3 * 652)) for i, q in enumerate(ps)]; S.save(O / "round_temple.jpg", quality=90); print("TEMPLE_DONE")
