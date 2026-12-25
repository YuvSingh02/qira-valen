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
FACE = [(603, 203), (626, 203), (636, 208), (645, 214), (651, 219), (660, 222), (669, 228), (682, 237), (692, 250), (697, 265), (697, 285), (693, 305), (688, 325), (678, 345), (664, 362), (654, 373), (640, 384), (620, 388), (600, 385), (583, 377), (566, 366), (552, 352), (542, 335), (535, 315), (531, 298), (528, 275), (527, 264), (537, 249), (547, 238), (557, 228), (567, 222), (580, 219), (590, 212)]
PROT = binary_erosion(poly(FACE, .1) > .5, iterations=1) & (binary_erosion(poly(FACE, .1) > .5, iterations=4) | ((X > 552) & (X < 668)))      # hair contact shadow at the face edge is not locked
PROT |= poly([(592, 366), (650, 366), (642, 392), (640, 425), (596, 430), (597, 394)], .1) > .5                          # chin and neck joint stays original
HULL = [(640, 50), (560, 50), (478, 92), (430, 158), (404, 228), (394, 300), (380, 380), (378, 456), (392, 520), (384, 570), (396, 614), (440, 634), (502, 634), (550, 592), (580, 560), (590, 480), (594, 430), (597, 394), (606, 389), (632, 389), (642, 392), (640, 425), (643, 500), (652, 545), (686, 590), (714, 626), (760, 634), (802, 650), (816, 604), (838, 592), (846, 520), (855, 484), (855, 330), (836, 220), (780, 118), (700, 62)]
HAIRLINE = [(613, 141), (646, 146), (670, 160), (683, 182), (687, 206), (693, 226), (697, 246), (697, 268), (640, 262), (580, 262), (528, 268), (529, 246), (533, 226), (539, 206), (543, 182), (556, 160), (580, 146)]
FORE = (poly(HAIRLINE, .1) > .5)
sk_ok = person(F) & (F[..., 0] - F[..., 2] > 20) & (lum(F) > 105) & (Y < 700); wsk = binary_erosion(sk_ok, iterations=3).astype(float)
def nb(v, w, s): return gaussian_filter(v * w[..., None], (s, s, 0)) / np.maximum(gaussian_filter(w, s), 1e-5)[..., None]
SK = nb(F, wsk, 14); far = gaussian_filter(wsk, 14) < .02; SK = np.where(far[..., None], nb(F, wsk, 45), SK); fc = F[165:205, 598:628].mean((0, 1))
def wave(seed, sx, sy, a): n = gaussian_filter(np.random.default_rng(seed).normal(0, 1, (H, W)), (sy, sx)); return (1 + a * n / n.std())[..., None]
HC = np.array([46., 36., 31.])
BODY = poly([(566, 360), (563, 400), (561, 426), (546, 446), (502, 455), (441, 459), (423, 465), (407, 474), (391, 488), (380, 500), (372, 520), (372, 720), (862, 720), (862, 500), (853, 491), (842, 482), (828, 473), (800, 461), (728, 454), (680, 444), (665, 426), (662, 400), (662, 360)], 1.5)
def undressed():
    """master with the hair removed by hand-painted guide: wall, neck, shoulders, straps, ears, forehead"""
    h = poly(HULL, 1); g = over(F, h, P); body = BODY; g = over(g, h * body, SK)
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
S0 = F
SKULL = poly([(524, 262), (517, 225), (516, 190), (526, 150), (552, 113), (582, 95), (613, 90), (646, 95), (676, 113), (702, 150), (711, 190), (710, 225), (703, 262)], 2)
_k = person(F) & (lum(F) < 105) & (Y < 640) & (Y > 70); _l, _v = lum(F)[_k], F[_k]; _mid = np.arange(8, 104, 8); _col = np.array([(lambda q: q / (q @ [.299, .587, .114]))(_v[(_l >= p - 4) & (_l < p + 4)].mean(0)) for p in _mid])
def tint(a, m):
    """edited hair takes the master's own dark brown; brightness unchanged"""
    x = lum(a); u = x[..., None] * np.stack([np.interp(x, _mid, _col[:, i]) for i in range(3)], -1); sk = a[..., 0] - a[..., 2] > 24; FACEZ = gaussian_filter(binary_dilation((poly(HAIRLINE, .1) > .5) | PROT, iterations=5).astype(float), 1.5); w = (1 - FACEZ) * gaussian_filter(((gaussian_filter(x, 1) < 112) & ~sk & (a[..., 2] - a[..., 0] < 48) & (m > 0) & ((Y < 440) | (a[..., 2] - a[..., 0] < 20))).astype(float), 1.2); return over(a, w * .8, u)
isk0 = lambda v: gaussian_filter(((v[..., 0] - v[..., 2] > 12) & (lum(v) > 60)).astype(float), 2) > .55
def membrane(r, m):
    """tone of NEW skin is bent to meet the untouched skin at every shared border (Laplace interpolation); untouched pixels never move"""
    isk = lambda v: (v[..., 0] - v[..., 2] > 12) & (lum(v) > 54) & (v[..., 2] - v[..., 0] < 0); new = binary_erosion((m > .5) & isk(gaussian_filter(r, (1, 1, 0))) & (Y > 120), iterations=1); old = (m <= 0) & isk(gaussian_filter(S0, (1, 1, 0))) & (Y < 716) & (X > 372) & (X < 860)
    dn, do = edt(~new), edt(~old); ring = (dn < 5) & (do < 5) & (new | old); D = nb(S0, old.astype(float), 3.0) - nb(r, new.astype(float), 3.0); D = np.clip(D, -70, 70); q = 3; sl = (slice(100, 720, q), slice(372, 862, q)); N, R_, V = new[sl] | ring[sl], ring[sl], D[sl]; c = np.where(R_[..., None], V, 0.); w = R_.astype(float)
    c = np.where(R_[..., None], V, nb(V, w, 12)); nb4 = lambda z: np.stack([np.roll(z, 1, 0), np.roll(z, -1, 0), np.roll(z, 1, 1), np.roll(z, -1, 1)]); k = N.astype(float); ks = nb4(k).sum(0)
    for _ in range(2500): u = (nb4(c * k[..., None])).sum(0) / np.maximum(ks, 1)[..., None]; c = np.where(R_[..., None], V, np.where((k > 0)[..., None] & (ks > 0)[..., None], u, c))
    C = np.zeros((H, W, 3)); C[100:720, 372:862] = cv2.resize(c.astype(np.float32), (490, 620), interpolation=cv2.INTER_LINEAR); wt = gaussian_filter(new.astype(float), 1.2) * (m > 0); return r + C * wt[..., None]
def fin(p, m):
    """skin tone met at the borders, wall = shared plate, invented moles removed, grain matched, untouched pixels written back exactly"""
    r = membrane(rgb(p), m); wl = nb(P, np.ones((H, W)), 3); L = lum(r); al = np.clip((lum(wl) - L - 10) / 48, 0, 1); per = binary_erosion(person(r), iterations=2); al = np.maximum(al * (edt(~(L < 88)) < 9), gaussian_filter((per & (Y > 0)).astype(float), .8) * ((edt(~(L < 88)) < 14) | (r[..., 0] - r[..., 2] > 16) | (r[..., 2] - r[..., 0] > 30))); al = np.where((r[..., 0] - r[..., 2] > 16) & person(r), 1, al); al = np.maximum(np.maximum(al, BODY * (Y > 440)), SKULL * (lum(r) < lum(wl) - 4)); r = over(r, (1 - al) * (m > 0), P)
    isk = (r[..., 0] - r[..., 2] > 14) & (lum(gaussian_filter(r, (2, 2, 0))) > 95) & (m > .5); zone = binary_erosion(isk, iterations=4); b = cv2.morphologyEx(np.clip(gaussian_filter(lum(r), .8), 0, 255).astype(np.uint8), cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))); z = binary_dilation((b > 6.5) & zone & ((Y > 392) | ((Y < 205) & (Y > 150))), iterations=2); r = cv2.inpaint(np.clip(r, 0, 255).astype(np.uint8), (z * 255).astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(float)
    seam = (m > 0) & (edt(m > 0) < 5.5) & isk0(r) & isk0(S0) ; r[m <= 0] = S0[m <= 0]; r = cv2.inpaint(np.clip(r, 0, 255).astype(np.uint8), (seam * 255).astype(np.uint8), 4, cv2.INPAINT_TELEA).astype(float)      # heal the seam on the edited side only
    r = tint(r, m); n = np.random.default_rng(12).normal(0, 1, (H, W)); n = gaussian_filter(n, .55); n -= gaussian_filter(n, 1.2); r = r + (n / n.std() * 1.9 * m * person(r))[..., None]; r[m <= 0] = S0[m <= 0]; r[PROT] = F[PROT]; png(r, p.with_name(p.stem + "_f.png")); return r
def sheet(ps, out): S = Image.new("RGB", (len(ps) * 484, 720)); [S.paste(Image.open(q).convert("RGB").crop(BOX), (i * 484, 0)) for i, q in enumerate(ps)]; S.save(out, quality=90)
if __name__ == "__main__":
    if cmd == "guides":
        for n in (2, 3, 4, 5): g, m = style(n); png(g, O / f"g{n}.png"); png(m * 255., O / f"m{n}.png")
    if cmd == "base":
        g, m = style(3); ps = []
        for i, (sd, t) in enumerate(((2613222, .985), (2613224, .985))): p = O / f"s3_base{'abcde'[i]}.png"; M.crop_gen(p, F, g, m, BOX, [], BASE + TXT[3] + END, sd, t, SIZE); fin(p, m); ps.append(p.with_name(p.stem + "_f.png"))
        sheet(ps, O / "round_base.jpg"); print("BASE_DONE")
    if cmd in ("lock", "styles"):
        _, m3 = style(3); fin(O / f"s3_base{sys.argv[5]}.png", m3); png(rgb(O / f"s3_base{sys.argv[5]}_f.png"), O / "ref_forehead_base.png"); B = rgb(O / "ref_forehead_base.png"); png(m3 * 255., O / "mask_total_3.png")
        INNER = binary_erosion(FORE, iterations=7) | PROT; CAPR = gaussian_filter((binary_dilation(SKULL > .5, iterations=12) & (Y < 250)).astype(float), 2); PT = poly([(566, 104), (556, 4), (720, 2), (855, 50), (855, 464), (728, 457), (684, 446), (667, 430), (663, 402), (664, 380), (683, 354), (698, 320), (704, 304), (719, 296), (720, 240), (716, 196), (706, 150), (690, 116)], 1.5) * (1 - PROT)
        clean = over(B, PT * (1 - BODY * (Y > 440)), P); hold = lambda m, keep: np.where(keep, 0, m * (1 - gaussian_filter(keep.astype(float), 1.2)))
    if cmd == "styles":
        S0 = B; jobs = {}; g2, _ = style(2); hp = poly([(613, 80), (566, 88), (522, 118), (498, 170), (490, 260), (484, 380), (474, 500), (466, 646), (552, 650), (560, 520), (556, 420), (544, 372), (528, 320), (523, 270), (530, 226), (548, 184), (580, 154), (613, 138), (646, 154), (678, 184), (696, 226), (702, 270), (698, 320), (684, 372), (672, 420), (668, 520), (676, 650), (762, 646), (752, 500), (742, 380), (736, 260), (728, 170), (704, 118), (660, 88)], .1) > .5
        t = HC * wave(5, 2.2, 60, .28); g = over(clean, gaussian_filter(hp.astype(float), 2), t); m = np.maximum(gaussian_filter(binary_dilation(hp, iterations=15).astype(float), 2), PT); m = np.maximum(m, CAPR * (Y < 140)); jobs[2] = (over(g, PROT.astype(float), F), hold(m, PROT | (binary_erosion(FORE, iterations=2) & ~binary_dilation(hp, iterations=7))))
        g = clean.copy(); r_ = ((X - 617) / 60) ** 2 + ((Y - 58) / 42) ** 2 + .12 * np.sin(X / 7) + .12 * np.sin(Y / 6); g = over(g, np.clip((1 - r_) * 8, 0, 1), HC * 1.15 * wave(7, 7, 7, .45)); c = cap(B); band = CAPR * (1 - gaussian_filter(INNER.astype(float), 1.5)); g = over(g, band * (np.abs(c - B).max(-1) > 3), c * wave(13, 5, 9, .22)); g = over(g, INNER.astype(float), B); e = np.maximum(np.maximum(band, PT), poly([(520, 100), (520, 4), (712, 4), (712, 100)], 4))
        for pts in ([(529, 214), (519, 260), (513, 310), (519, 362), (523, 360), (518, 310), (526, 262), (535, 222)], [(697, 214), (708, 260), (713, 310), (706, 360), (702, 358), (708, 310), (700, 262), (691, 222)]): q = poly(pts, 1); g = over(g, q, HC); e = np.maximum(e, gaussian_filter(binary_dilation(q > .3, iterations=7).astype(float), 1.5))
        jobs[4] = (over(g, PROT.astype(float), F), hold(e, INNER))
        bk = (poly([(526, 296), (518, 380), (508, 458), (562, 440), (566, 372), (540, 330)], 2) + poly([(702, 296), (710, 380), (720, 456), (664, 440), (662, 372), (688, 330)], 2)) * (1 - PROT) * (1 - poly([(566, 360), (563, 400), (561, 426), (546, 446), (502, 459), (728, 454), (680, 444), (665, 426), (662, 400), (662, 360)], 1)); g = over(clean, np.clip(bk, 0, 1), HC * .75); c = cap(B, 1); g = over(g, band * (np.abs(c - B).max(-1) > 3), c); g = over(g, INNER.astype(float), B)
        jobs[5] = (over(g, PROT.astype(float), F), hold(np.maximum(np.maximum(band, PT), gaussian_filter(binary_dilation(bk > .4, iterations=6).astype(float), 1.5)), INNER))
        ps = []
        for n, (g, m) in jobs.items():
            png(m * 255., O / f"mask_style_{n}.png")
            for i, t in enumerate((.97, .98, .985, .99)): p = O / f"s{n}_{'abcd'[i]}.png"; M.crop_gen(p, B, g, m, BOX, [], BASE + TXT[n] + END, 2613300 + n * 10 + i, t, SIZE); fin(p, m); ps.append(p.with_name(p.stem + "_f.png"))
        S = Image.new("RGB", (4 * 484, 3 * 724)); [S.paste(Image.open(q).convert("RGB").crop(BOX), (i % 4 * 484, i // 4 * 724)) for i, q in enumerate(ps)]; S.save(O / "round_styles.jpg", quality=90); print("STYLES_DONE")
    if cmd == "final":                                                         # final ... BASE s2 s4 s5 ; sheets + verification, no generation
        picks = {3: O / "ref_forehead_base.png", 2: O / f"s2_{sys.argv[6]}_f.png", 4: O / f"s4_{sys.argv[7]}_f.png", 5: O / f"s5_{sys.argv[8]}_f.png"}; names = {1: "original_waves", 2: "straight_middle_part", 3: "high_ponytail", 4: "messy_bun", 5: "wet_slicked_back"}; m3 = rgb(O / "mask_total_3.png")[..., 0] > 0; A, REP = {1: F.astype(np.uint8)}, {}
        D = O / "final"; D.mkdir(exist_ok=True); fmask = {}
        for n, p in picks.items():
            a = rgb(p); em = m3 | ((rgb(O / f"mask_style_{n}.png")[..., 0] > 0) if n != 3 else False); em &= ~PROT; fmask[n] = em
            z = gaussian_filter((((Y > 196) & (Y < 250) & ((X < 560) | (X > 668)) & (X > 526) & (X < 700)) & em & (lum(a) > 118) & (a[..., 0] - a[..., 2] < 34)).astype(float), 2.2) * em; good = ((a[..., 0] - a[..., 2] > 36) & (lum(a) > 118) & (Y > 180) & (Y < 300) & (X > 520) & (X < 705)).astype(float); loc = nb(a, good, 9); a = over(a, np.clip(z * 1.5, 0, 1), loc * .97)          # glare at the brow tail
            b = gaussian_filter(((a[..., 2] - a[..., 0] > 3) & em & (Y < 400) & (lum(a) < 130)).astype(float), 1.2) * em; x = lum(a); a = over(a, np.clip(b * 1.4, 0, 1), x[..., None] * np.stack([np.interp(x, _mid, _col[:, i]) for i in range(3)], -1)); a[~em] = F[~em]; A[n] = np.clip(np.rint(a), 0, 255).astype(np.uint8)
        face = poly(FACE, .1) > .5
        for n in (1, 2, 3, 4, 5):
            q = D / f"QIRA_V2_hair_{n}_{names[n]}.png"; Image.fromarray(A[n]).save(q); a = rgb(q); d = np.abs(a - F).max(-1)
            if n == 1: REP[names[n]] = dict(sha256=hashlib.sha256(q.read_bytes()).hexdigest(), identical_to_master=bool(d.max() == 0)); continue
            REP[names[n]] = dict(sha256=hashlib.sha256(q.read_bytes()).hexdigest(), locked_face_pixels=int((PROT & face).sum()), locked_face_max_diff=int(d[PROT].max()), locked_face_changed_pixels=int((d[PROT] > 0).sum()), locked_share_of_visible_face_pct=round(100 * (PROT & face).sum() / face.sum(), 1), face_edge_rim_mean_diff=round(float(d[face & ~PROT].mean()), 1), outside_mask_changed_pixels=int((d[~fmask[n]] > 0).sum()), edited_area_pct_of_image=round(100 * fmask[n].mean(), 1))
        core = binary_erosion(FORE, iterations=8) & ~face; k = [np.abs(A[3].astype(int) - A[n].astype(int)).max(-1)[core] for n in (4, 5)]; REP["forehead_reference"] = dict(pixels=int(core.sum()), max_diff_bun_vs_ponytail=int(k[0].max()), max_diff_wet_vs_ponytail=int(k[1].max())); hp = lum(A[2].astype(float)) < 70; REP["forehead_reference"]["straight_identical_share_pct"] = round(100 * float((np.abs(A[3].astype(int) - A[2].astype(int)).max(-1)[core] == 0).mean()), 1)
        (D / "verification.json").write_text(json.dumps(REP, indent=1)); L = ["1 ORIGINAL (control)", "2 STRAIGHT, MIDDLE PART", "3 HIGH PONYTAIL", "4 MESSY BUN", "5 WET, SLICKED BACK"]; ft = ImageFont.load_default(size=34)
        def grid(rows, w, h, out):
            S = Image.new("RGB", (5 * (w + 10), len(rows) * (h + 56)), (12, 12, 12)); dr = ImageDraw.Draw(S)
            for r_, (t, ims) in enumerate(rows):
                for i, im in enumerate(ims): S.paste(im.resize((w, h), Image.LANCZOS), (i * (w + 10), r_ * (h + 56) + 50)); dr.text((i * (w + 10) + 8, r_ * (h + 56) + 6), (L[i] if r_ == 0 else t if i == 0 else ""), fill=(255, 210, 0), font=ft)
            S.save(out, quality=89)
        P5 = [Image.fromarray(A[n]) for n in (1, 2, 3, 4, 5)]; grid([("", P5)], 760, 1070, D / "sheet_1_hairstyles.jpg"); grid([("", [i.crop((492, 70, 732, 410)) for i in P5])], 720, 1020, D / "sheet_2_faces.jpg")
        bx = (512, 128, 716, 400); iso = lambda a, k: Image.fromarray(np.where(gaussian_filter(k.astype(float), .7)[..., None] > .5, a, 18).astype(np.uint8)).crop(bx); whole = face | FORE; hr = {n: (lum(gaussian_filter(A[n].astype(float), (1, 1, 0))) < 72) & (Y < 215) & ~face for n in A}
        grid([("", [iso(A[n], face) for n in (1, 2, 3, 4, 5)]), ("Inner face plus exposed forehead (hair removed)", [iso(A[n], whole & ~hr[n]) for n in (1, 2, 3, 4, 5)]), ("Difference from the master inside the face, x8", [Image.fromarray(np.where(face[..., None], np.clip(np.abs(A[n].astype(int) - A[1].astype(int)) * 8, 0, 255), 18).astype(np.uint8)).crop(bx) for n in (1, 2, 3, 4, 5)])], 600, 800, D / "sheet_3_inner_face.jpg"); print("FINAL", json.dumps(REP))
