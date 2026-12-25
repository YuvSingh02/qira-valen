#!/usr/bin/env python3
"""Controlled hairstyle test on the approved V2 front master. Face pixels are locked; klein 4B (4 steps) edits only the hair mask.
  hair_test.py guides FRONT PLATE OUT | base ... | styles ... BASE_LETTER | final ... picks   (never writes to the masters)"""
import sys, json, hashlib
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_dilation, binary_erosion, distance_transform_edt as edt, gaussian_filter
import masters as M
from masters import rgb, lum, over, poly, person, png, ss, X, Y, W, H
cmd, FP, PP, O = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]); O.mkdir(parents=True, exist_ok=True); F, P = rgb(FP), rgb(PP); BOX, SIZE = (376, 0, 856, 720), (960, 1440)
# protected inner face: visible skin, brows, eyes, nose, lips, cheeks, jaw, chin of the master
FACE = [(596, 160), (630, 160), (637, 180), (643, 200), (652, 216), (664, 224), (682, 234), (692, 248), (697, 264), (697, 285), (693, 305), (688, 325), (678, 345), (664, 362), (654, 373), (640, 384), (620, 388), (600, 385), (583, 377), (566, 366), (552, 352), (542, 335), (535, 315), (531, 298), (528, 275), (527, 264), (537, 247), (547, 234), (558, 222), (580, 215), (585, 200), (590, 180)]
PROT = binary_erosion(poly(FACE, .1) > .5, iterations=1)
HULL = [(640, 50), (560, 50), (478, 92), (430, 158), (404, 228), (394, 300), (380, 380), (378, 456), (392, 520), (384, 570), (396, 614), (440, 634), (502, 634), (546, 592), (566, 560), (578, 480), (588, 430), (592, 394), (604, 389), (636, 389), (648, 392), (646, 425), (650, 500), (660, 545), (690, 590), (714, 626), (760, 634), (802, 650), (816, 604), (838, 592), (846, 520), (855, 484), (855, 330), (836, 220), (780, 118), (700, 62)]
HAIRLINE = [(613, 141), (646, 146), (670, 160), (683, 182), (687, 206), (693, 226), (697, 246), (697, 268), (640, 262), (580, 262), (528, 268), (529, 246), (533, 226), (539, 206), (543, 182), (556, 160), (580, 146)]
FORE = (poly(HAIRLINE, .1) > .5)
sk_ok = person(F) & (F[..., 0] - F[..., 2] > 20) & (lum(F) > 105) & (Y < 700); wsk = binary_erosion(sk_ok, iterations=3).astype(float)
def nb(v, w, s): return gaussian_filter(v * w[..., None], (s, s, 0)) / np.maximum(gaussian_filter(w, s), 1e-5)[..., None]
SK = nb(F, wsk, 14); far = gaussian_filter(wsk, 14) < .02; SK = np.where(far[..., None], nb(F, wsk, 45), SK); fc = F[165:205, 598:628].mean((0, 1))
def wave(seed, sx, sy, a): n = gaussian_filter(np.random.default_rng(seed).normal(0, 1, (H, W)), (sy, sx)); return (1 + a * n / n.std())[..., None]
HC = np.array([46., 36., 31.])
def undressed():
    """master with the hair removed by hand-painted guide: wall, neck, shoulders, straps, ears, forehead"""
    h = poly(HULL, 1); g = over(F, h, P); body = poly([(566, 360), (563, 400), (561, 426), (546, 446), (502, 459), (446, 465), (398, 481), (380, 500), (380, 660), (850, 660), (850, 492), (828, 471), (800, 461), (728, 454), (680, 444), (665, 426), (662, 400), (662, 360)], 2); g = over(g, h * body, SK)
    under = np.exp(-((Y - 396) / 16) ** 2) * (np.abs(X - 613) < 52) * body; g = g * (1 - .16 * under * h)[..., None]
    for pts in ([(468, 460), (492, 460), (500, 624), (462, 624)], [(730, 456), (756, 456), (766, 624), (727, 624)]): g = over(g, poly(pts, 1.2) * h, np.array([48., 66., 158.]))
    head = poly([(528, 262), (530, 300), (536, 318), (543, 338), (553, 354), (567, 368), (584, 379), (601, 388), (620, 391), (641, 387), (656, 376), (666, 364), (680, 347), (690, 326), (695, 306), (699, 286), (699, 262)], 1.5); g = over(g, head * h, SK)
    for cx in (519, 706): e = np.clip((1 - ((X - cx) / 10) ** 2 - ((Y - 270) / 31) ** 2) * 6, 0, 1); g = over(g, e, SK * .92 if cx < 600 else SK * .85)
    g = over(g, gaussian_filter(FORE.astype(float), 1.5), fc * (1 - .10 * ((X - 613) / 85) ** 2)[..., None]); return over(g, gaussian_filter(PROT.astype(float), .8), F), h
def cap(g, shine=0):
    c = poly([(520, 262), (513, 225), (512, 190), (522, 148), (548, 110), (580, 92), (613, 87), (648, 92), (680, 110), (706, 148), (715, 190), (714, 225), (706, 262), (697, 246), (693, 226), (687, 206), (683, 182), (670, 160), (646, 146), (613, 141), (580, 146), (556, 160), (543, 182), (539, 206), (533, 226), (529, 246)], 2.0); t = HC * wave(3, 3, 22, .30)
    if shine: t = t * .75 + 70 * np.clip(gaussian_filter(np.random.default_rng(8).normal(0, 1, (H, W)), (26, 1.3)) * 14 - .9, 0, 1)[..., None]
    return over(g, c, t)
STY = {}
def style(n):
    g, h = undressed(); m = h.copy(); t = HC * wave(5, 2.2, 60, .28)
    if n == 2:
        g = over(g, poly([(613, 80), (566, 88), (522, 118), (498, 170), (490, 260), (484, 380), (474, 500), (466, 646), (552, 650), (560, 520), (556, 420), (544, 372), (528, 320), (523, 270), (530, 226), (548, 184), (580, 154), (613, 138), (646, 154), (678, 184), (696, 226), (702, 270), (698, 320), (684, 372), (672, 420), (668, 520), (676, 650), (762, 646), (752, 500), (742, 380), (736, 260), (728, 170), (704, 118), (660, 88)], 2), t); m = np.maximum(m, poly([(460, 600), (560, 600), (560, 662), (460, 662)], 4)); m = np.maximum(m, poly([(664, 600), (768, 600), (768, 662), (664, 662)], 4))
    if n == 3:
        g0 = poly([(640, 78), (652, 48), (690, 34), (728, 52), (752, 110), (764, 200), (766, 300), (756, 392), (738, 430), (722, 380), (728, 280), (722, 190), (700, 120)], 3); g = over(g, g0, HC * wave(6, 5, 40, .35)); g = cap(over(g, poly([(588, 92), (596, 58), (632, 46), (668, 60), (668, 100)], 3), HC)); m = np.maximum(m, poly([(570, 100), (580, 44), (640, 16), (720, 14), (780, 80), (795, 300), (780, 460), (700, 460), (690, 100)], 4))
    if n == 4:
        r = ((X - 617) / 58) ** 2 + ((Y - 56) / 40) ** 2 + .10 * np.sin(X / 7) + .10 * np.sin(Y / 6); g = over(g, np.clip((1 - r) * 8, 0, 1), HC * 1.15 * wave(7, 7, 7, .45)); g = cap(g); m = np.maximum(m, poly([(520, 120), (530, 6), (706, 6), (716, 120)], 4))
        for pts in ([(528, 214), (519, 260), (513, 310), (520, 356), (523, 354), (518, 310), (525, 262), (534, 222)], [(698, 214), (707, 260), (712, 310), (704, 352), (701, 350), (707, 310), (701, 262), (692, 222)]): g = over(g, poly(pts, 1), HC)
    if n == 5: g = over(g, poly([(532, 300), (524, 380), (518, 450), (562, 440), (566, 372)], 3) + poly([(696, 300), (704, 380), (710, 450), (664, 440), (662, 372)], 3), HC * .7); g = cap(g, 1)
    g = over(g, gaussian_filter(PROT.astype(float), .8), F); m = m * (1 - gaussian_filter(PROT.astype(float), 1.0)); m[PROT] = 0; return g, m
BASE = "Turn this into one seamless real photograph of the same 25 year old woman, facing the camera, with exactly the same face, expression, neck, shoulders and royal blue bikini straps. Only her hair is different. "
TXT = {2: "Her hair is long, perfectly straight, sleek dark brown, with a clean middle part and no bangs at all; the straight lengths fall in front of both shoulders to the chest. The forehead between the two sides is bare.",
       3: "Her dark brown hair is pulled back into a high ponytail: smooth tight hair on the scalp, the tail rises at the crown and falls behind her on one side. No bangs. The whole forehead and natural hairline are visible, both ears are visible, neck and shoulders are bare.",
       4: "Her dark brown hair is in a casual messy bun on top of the head, loosely twisted, with a few thin loose strands beside the ears. No bangs. The whole forehead and natural hairline are visible.",
       5: "Her dark brown hair is soaking wet and combed straight back flat against the head, glossy wet strands with comb lines, falling behind the neck. No bangs. The whole forehead and natural hairline are visible, both ears are visible."}
END = " Natural hairline with fine baby hairs, bare natural skin with real pores, no smoothing, no make-up change." + M.PHOTO
def fin(p, m):
    """wall outside the head comes from the shared plate; protected pixels are written back exactly; fine grain on edited skin and hair"""
    r = rgb(p); d = edt(~person(r)); r = over(r, ss((d - 12) / 24) * (m > .02), P); n = np.random.default_rng(12).normal(0, 1, (H, W)); n = gaussian_filter(n, .55); n -= gaussian_filter(n, 1.2); r = r + (n / n.std() * 1.7 * m * person(r))[..., None]; r[m <= 0] = F[m <= 0]; r[PROT] = F[PROT]; png(r, p); return r
def sheet(ps, out): S = Image.new("RGB", (len(ps) * 484, 720)); [S.paste(Image.open(q).convert("RGB").crop(BOX), (i * 484, 0)) for i, q in enumerate(ps)]; S.save(out, quality=90)
if __name__ == "__main__":
    if cmd == "guides":
        for n in (2, 3, 4, 5): g, m = style(n); png(g, O / f"g{n}.png"); png(m * 255., O / f"m{n}.png")
    if cmd == "base":
        g, m = style(3); ps = []
        for i, (sd, t) in enumerate(((2613201, .95), (2613202, .97), (2613203, .97), (2613204, .98), (2613205, .985))): p = O / f"s3_base{'abcde'[i]}.png"; M.crop_gen(p, F, g, m, BOX, [], BASE + TXT[3] + END, sd, t, SIZE); fin(p, m); ps.append(p)
        sheet(ps, O / "round_base.jpg"); print("BASE_DONE")
