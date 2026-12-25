#!/usr/bin/env python3
"""Identity correction for the V2 side and three-quarter heads, guided by the approved V1 images (owner's request).
Cand 1: V1 face geometry inside the V2 hair. Cand 2: V1 head incl. its hair. Both blended by klein 4B, 4 steps. Pixels below the neck are kept.
  faces_v1.py init V1DIR MASTERS_FINAL OUT | gen ... | sheet V1DIR FINAL OUT C5 side1 side2 tq1 tq2"""
import sys, json, hashlib
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from scipy.ndimage import binary_dilation, distance_transform_edt as edt, gaussian_filter
import masters as M
from masters import rgb, lum, over, poly, person, png, ss, X, Y, W, H
cmd, V, D, O = sys.argv[1], *(Path(p) for p in sys.argv[2:5]); O.mkdir(parents=True, exist_ok=True); U = 2.56
PROFILE = [(284, 212), (290, 235), (302, 262), (316, 282), (325, 291), (326, 302), (320, 319), (305, 338), (293, 356), (277, 375), (270, 388), (271, 398), (281, 409), (300, 418), (304, 428), (303, 440), (296, 447), (298, 455), (303, 463), (306, 471), (301, 477), (301, 488), (306, 497), (314, 505), (311, 530), (314, 545), (323, 559), (341, 566), (380, 568), (425, 564)]   # V1 profile traced by hand
PT = [(x / 2.56, y / 2.56) for x, y in PROFILE]
SET = dict(
 side=dict(src="qira_18", flip=1, at=(148, 123), to=(546, 250), k=1.4746,
   face=PT[1:] + [(206, 202), (222, 172), (215, 146), (190, 132), (165, 110), (142, 92)],
   head=PT + [(206, 206), (222, 204), (236, 236), (270, 264), (310, 302), (352, 338), (378, 300), (358, 200), (338, 90), (285, 12), (200, 2), (128, 18), (106, 55)]),
 three_quarter=dict(src="qira_08", flip=1, at=(176, 138), to=(572, 244), k=1.13,
   face=[(116, 105), (119, 180), (130, 228), (160, 264), (202, 268), (246, 236), (280, 190), (284, 150), (262, 120), (235, 98), (205, 62), (172, 45), (145, 78)],
   head=[(62, 372), (48, 300), (58, 150), (100, 40), (150, 0), (260, 0), (332, 60), (368, 170), (376, 270), (384, 372), (250, 372), (240, 330), (252, 262), (202, 270), (160, 266), (136, 262), (142, 300), (122, 372)]))
def load(n):
    im = Image.open(next(p for p in (V / f"{n}.png", V / f"{n}.webp") if p.exists())).convert("RGB"); return im
def init(view):
    s = SET[view]; P = rgb(D / "background_plate.png"); B = rgb(D / f"QIRA_V2_master_{view}.png"); im = load(s["src"]); im = ImageOps.mirror(im) if s["flip"] else im; a = np.asarray(im).astype(float); f = s["k"] / U; A = np.float32([[f, 0, s["to"][0] - s["at"][0] * U * f], [0, f, s["to"][1] - s["at"][1] * U * f]])
    m = np.full(a.shape[:2], cv2.GC_PR_BGD, np.uint8); h = Image.new("L", im.size, 0); ImageDraw.Draw(h).polygon([(x * U, y * U) for x, y in s["head"]], fill=255); h = np.asarray(h) > 0; m[h] = cv2.GC_PR_FGD; m[cv2.erode(h.astype(np.uint8), np.ones((45, 45))) > 0] = cv2.GC_FGD; m[~binary_dilation(h, iterations=25)] = cv2.GC_BGD
    cv2.setRNGSeed(1); cv2.grabCut(a.astype(np.uint8), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK); lm = gaussian_filter(lum(a), 1.5); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; hp = (lm < 112) | (a[..., 0] - a[..., 2] > 16)
    if view == "side": fz = Image.new("L", im.size, 0); ImageDraw.Draw(fz).polygon([(x * U, y * U) for x, y in s["face"]], fill=255); core = ((m & 1) > 0) & (lm < 112); core = cv2.morphologyEx(core.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9))) > 0; cut = gaussian_filter(((core | (np.asarray(fz) > 0)) & h).astype(float), 1.2)
    else: cut = gaussian_filter((((m & 1) > 0) & h & hp).astype(float), 1.5)
    w = cv2.warpAffine(a.astype(np.float32), A, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE).astype(float); cut = cv2.warpAffine(cut.astype(np.float32), A, (W, H), flags=cv2.INTER_LINEAR).astype(float)
    pt = lambda q: [((x - s["at"][0]) * s["k"] + s["to"][0], (y - s["at"][1]) * s["k"] + s["to"][1]) for x, y in q]; fm = poly(pt(s["face"]), 2); hm = poly(pt(s["head"]), 3)
    sk = lambda v, z: v[z & (v[..., 0] - v[..., 2] > 18) & (lum(v) > 105)].mean(0); z = fm > .9; w = w * np.clip(sk(B, z) / sk(w, z), .8, 1.25)
    out = {}
    for c, q in ((1, fm * cut), (2, hm * cut)):
        g = B.copy(); er = poly([(430, 215), (548, 215), (560, 300), (560, 398), (520, 412), (430, 412)], 2) if view == "side" else np.zeros((H, W)); er = er * (person(B) | (X < 520)); g = over(g, er * (1 - (c == 0)), P)
        if view == "side": keep = poly([(536, 372), (640, 372), (640, 470), (536, 470), (528, 400)], 3); g = over(g, keep, B)
        g = over(g, np.clip(q, 0, 1), w); png(g, O / f"{view}_init{c}.png")
        em = np.maximum(poly(pt(s["face"]), 1), 0) if c == 1 else np.maximum(hm, poly([(440, 60), (850, 60), (850, 560), (440, 560)], 1) * (binary_dilation(person(B), iterations=6) & (Y < 470) & ((X > 600) | (Y < 220) | (view != "side"))))
        em = binary_dilation(em > .5, iterations=12 if c == 1 else 10) | ((er > .3) & (view == "side")) | ((c == 2) & binary_dilation((lum(gaussian_filter(B, (2, 2, 0))) < 80) & person(B) & (Y > 380) & (Y < 742) & (X > 420) & (X < 870), iterations=9)); png(em * 255., O / f"{view}_mask{c}.png"); out[c] = (g, gaussian_filter(em.astype(float), 5))
    im.crop((int(20 * U), 0, 1024, 1024) if view == "side" else (0, 0, 1024, 1024)).resize((1024, 1024) if view != "side" else (960, 1024), Image.LANCZOS).save(O / f"{view}_v1ref.png"); return B, P, out
HEADP = ("Make the first image one seamless real photograph. The woman's face must be exactly the face in the second image: identical nose shape and nose length, identical eyes and eyelids, brows, lips, cheeks, jawline and chin, same facial proportions and same calm neutral expression. Keep the head angle, position and size of the first image. "
         "She is 25 years old, even clear skin with natural pores. Dark brown wavy hair with soft curtain bangs, same as in the first image. Royal blue bikini straps.") + M.PHOTO
if __name__ == "__main__" and cmd in ("init", "gen"):
    for v, name in (("side", "exact 90 degree left profile. "), ("three_quarter", "three-quarter view facing left. ")):
        B, P, C = init(v)
        if cmd == "init": continue
        for c, (g, m) in C.items():
            for i, (sd, t) in enumerate(((2613101, .55), (2613102, .72), (2613103, .84))):
                p = O / f"{v}_c{c}{'abc'[i]}.png"; M.crop_gen(p, B, g, m, M.HEAD_BOX, [O / f"{v}_v1ref.png"], HEADP + " Seen in " + name, sd, t, M.HEAD_SIZE); r = rgb(p); d = edt(~person(r)); w = ss((d - 14) / 26) * (m > .02); r = over(r, w, P); keep = Y > 754; r[keep] = B[keep]; png(r, p)
        bx = (410, 60, 870, 560); T = lambda im: im.crop(bx).resize((480, 522), Image.LANCZOS); S = Image.new("RGB", (4 * 485, 2 * 527))
        for c in (1, 2): [S.paste(T(Image.open(O / f"{v}_{q}.png").convert("RGB")), (i * 485, (c - 1) * 527)) for i, q in enumerate((f"init{c}", f"c{c}a", f"c{c}b", f"c{c}c"))]
        S.save(O / f"{v}_round.jpg", quality=90)
    print("FACES_DONE")
