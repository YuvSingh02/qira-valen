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

HAIRP = ("Make the first image one seamless real photograph. Keep her face exactly as it is. Redraw only the hair around the face so it is natural and continuous: long, thick, dark brown hair in loose tousled natural waves with fine individual strands and soft curtain bangs, the same hair as in the second image, falling smoothly to the chest and shoulders without any cut line, patch or halo. Clean plain light grey wall behind her. Royal blue bikini straps.") + M.PHOTO
def calm(a, z):
    """soften small dark freckles by 65 percent; pores and shading stay"""
    L = gaussian_filter(lum(a), .8).astype(np.float32); b = cv2.morphologyEx(L, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))); return a * (1 + (.65 * np.clip(b - 1.5, 0, 40) * z / np.maximum(L, 60))[..., None])
if __name__ == "__main__" and cmd == "round2":
    for v in ("side", "three_quarter"):
        s0 = SET[v]; B, P, C = init(v); pt = lambda q: [((x - s0["at"][0]) * s0["k"] + s0["to"][0], (y - s0["at"][1]) * s0["k"] + s0["to"][1]) for x, y in q]; fz = poly(pt(s0["face"]), .1) > .5
        cheeks = [(300, 285), (640, 285), (640, 390), (520, 390), (560, 330), (545, 280)] if v == "side" else [(505, 262), (548, 262), (556, 292), (540, 312), (560, 330), (600, 318), (588, 268), (650, 262), (690, 290), (650, 350), (600, 392), (560, 392), (512, 330)]
        z = gaussian_filter((poly(cheeks, 3) * fz), 3)
        if v == "three_quarter": z = np.maximum(z, gaussian_filter(poly([(535, 160), (590, 160), (610, 208), (530, 208)], 2) * fz, 3))
        notsuit = ~binary_dilation((B[..., 2] - B[..., 0] > 30), iterations=2)
        for c in (1, 2):
            f = calm(rgb(O / f"{v}_c{c}b.png"), z); g0, m0 = C[c]; core = cv2.erode(fz.astype(np.uint8), np.ones((9, 9))) > 0
            if v == "three_quarter": core &= ~(poly([(480, 60), (700, 60), (700, 172), (480, 172)], .1) > .5)                        # fringe root may be redrawn
            g = over(f, 1 - np.clip(gaussian_filter(fz.astype(float), 3), 0, 1), f)
            if c == 1: e = binary_dilation(fz, iterations=30) & ~core & (person(f) | binary_dilation(person(f), iterations=5)); e &= ~((Y > 400) & (lum(gaussian_filter(B, (2, 2, 0))) > 105))
            else: e = (m0 > .5) & ~core; e |= binary_dilation(m0 > .5, iterations=8) & ~core & (Y < 700)
            e &= notsuit | (Y < 430)
            if v == "side": e &= ~((X < 560) & (Y > 205))
            e = gaussian_filter(e.astype(float), 3) * (1 - gaussian_filter(core.astype(float), 2) * core)
            for i, (sd, t) in enumerate(((2613111, .90), (2613112, .94), (2613113, .96), (2613114, .975))):
                p = O / f"{v}_r{c}{'abcd'[i]}.png"; M.crop_gen(p, g, g, e, M.HEAD_BOX, [O / f"{v}_v1ref.png"], HAIRP, sd, t, M.HEAD_SIZE); r = rgb(p); d = edt(~person(r)); r = over(r, ss((d - 16) / 26) * (Y < 700), P); r[754:] = B[754:]; png(r, p)
        bx = (400, 40, 890, 740); T = lambda im: im.crop(bx).resize((470, 671), Image.LANCZOS); S = Image.new("RGB", (4 * 475, 2 * 676))
        for c in (1, 2): [S.paste(T(Image.open(O / f"{v}_r{c}{q}.png")), (i * 475, (c - 1) * 676)) for i, q in enumerate("abcd")]
        S.save(O / f"{v}_round2.jpg", quality=88)
    print("ROUND2_DONE")

def hairtone(a, B):
    """hair colour from the approved front master, brightness kept"""
    F = rgb(D / "QIRA_V2_master_front.png"); k = person(F) & (lum(F) < 105) & (Y < 640); l = lum(F)[k]; v = F[k]; mid, col = [], []
    for p in range(6, 104, 8): q = (l >= p) & (l < p + 8); mid.append(p + 4); m = v[q].mean(0); col.append(m / (m @ [.299, .587, .114]))
    t = lum(a); u = t[..., None] * np.stack([np.interp(t, mid, np.array(col)[:, i]) for i in range(3)], -1); w = gaussian_filter((person(a) & (gaussian_filter(t, 1) < 98) & (Y < 742) & (a[..., 2] - a[..., 0] < 20)).astype(float), 1.5); return w, u
if __name__ == "__main__" and cmd == "round3":
    v = "side"; s0 = SET[v]; B, P, C = init(v); pt = lambda q: [((x - s0["at"][0]) * s0["k"] + s0["to"][0], (y - s0["at"][1]) * s0["k"] + s0["to"][1]) for x, y in q]; fz = poly(pt(s0["face"]), .1) > .5; a = rgb(O / "side_r2d.png"); w, u = hairtone(a, B); a = over(a, w * .9, u)
    red = (X < 560) & (Y < 215) & (a[..., 0] - a[..., 2] > 26) & ~fz; a = over(a, gaussian_filter(binary_dilation(red, iterations=3).astype(float), 2) * ~fz, np.where((lum(a) < 135)[..., None], u, P))
    tr = poly([(792, 380), (880, 380), (880, 660), (800, 660), (806, 560), (800, 470)], 6); a = over(a, tr, P); png(a, O / "side_r2x.png")           # trim the wing at the back so the outline falls in one line
    e = (binary_dilation(person(a) & (lum(gaussian_filter(a, (2, 2, 0))) < 95) & (a[..., 2] - a[..., 0] < 20) & (Y < 735), iterations=9) | (poly([(740, 340), (850, 340), (850, 640), (740, 640)], 1) > .5)) & ~cv2.dilate(fz.astype(np.uint8), np.ones((3, 3))).astype(bool); e &= ~((X < 575) & (Y > 232)) & ~((X < 700) & (Y > 560)); e = gaussian_filter(e.astype(float), 3)
    for i, (sd, t) in enumerate(((2613121, .95), (2613122, .97), (2613123, .97), (2613124, .98))):
        p = O / f"side_r3{'abcd'[i]}.png"; M.crop_gen(p, a, a, e, M.HEAD_BOX, [O / "side_v1ref.png"], HAIRP + " Exact left profile, hair falling down her back.", sd, t, M.HEAD_SIZE); r = rgb(p); w, u = hairtone(r, B); r = over(r, w * .8, u); r = over(r, ss((edt(~person(r)) - 16) / 26) * (Y < 700), P); r[754:] = B[754:]; png(r, p)
    S = Image.new("RGB", (5 * 475, 676)); [S.paste(Image.open(O / f"side_{q}.png").crop((400, 40, 890, 740)).resize((470, 671), Image.LANCZOS), (i * 475, 0)) for i, q in enumerate(("r2x", "r3a", "r3b", "r3c", "r3d"))]; S.save(O / "side_round3.jpg", quality=88); print("ROUND3_DONE")
if __name__ == "__main__" and cmd == "final":
    pick = dict(zip(("side1", "side2", "three_quarter1", "three_quarter2"), sys.argv[5:9])); fnt = ImageFont.load_default(size=30); meta = {}
    for v, refs in (("side", (("qira_18", 1), ("qira_22", 0))), ("three_quarter", (("qira_08", 1), ("qira_19", 1)))):
        B, P, _ = init(v); out = []
        for c in "12":
            r = rgb(O / f"{pick[v + c]}.png"); w, u = hairtone(r, B); r = over(r, w * (.8 if v == "three_quarter" else 0), u); r = over(r, ((X < 428) & (Y < 610) & (lum(gaussian_filter(r, (2, 2, 0))) > 105)).astype(float) if v == "three_quarter" else np.zeros((H, W)), P); r[754:] = B[754:]; p = O / f"QIRA_V2_{v}_candidate{c}.png"; png(r, p); q = rgb(p); out.append(p)
            meta[p.name] = dict(source=pick[v + c], sha256=hashlib.sha256(p.read_bytes()).hexdigest(), rows_below_754_max_diff=int(np.abs(q - B)[754:].max()), body_silhouette_diff_px=int((person(q) ^ person(B))[754:].sum()))
        full = [B.astype(np.uint8)] + [np.asarray(Image.open(p)) for p in out]; hb = (400, 50, 880, 626); S = Image.new("RGB", (5 * 610, 770 + 900), (12, 12, 12)); d = ImageDraw.Draw(S)
        for i, (n, fl) in enumerate(refs):
            im = load(n); im = ImageOps.mirror(im) if fl else im; bx = {"qira_18": (190, 0, 1000, 972), "qira_22": (330, 20, 830, 620), "qira_08": (60, 0, 913, 1024), "qira_19": (200, 0, 1000, 960)}[n]; S.paste(im.crop(bx).resize((600, 720), Image.LANCZOS), (i * 610, 45)); d.text((i * 610 + 8, 6), f"V1 APPROVED {i + 1}" + (" (mirrored)" if fl else ""), fill=(120, 220, 255), font=fnt)
        for i, (l, im) in enumerate(zip(("CURRENT V2", "CANDIDATE 1", "CANDIDATE 2"), full)):
            S.paste(Image.fromarray(im).crop(hb).resize((600, 720), Image.LANCZOS), ((i + 2) * 610, 45)); S.paste(Image.fromarray(im).resize((604, 850), Image.LANCZOS), ((i + 2) * 610, 815)); d.text(((i + 2) * 610 + 8, 6), l, fill=(255, 210, 0), font=fnt); d.text(((i + 2) * 610 + 8, 776), l + " full", fill=(255, 210, 0), font=fnt)
        d.multiline_text((30, 830), "Top row: faces.\nBottom row: full image.\n\nCandidate 1: V1 face, current V2 hair.\nCandidate 2: V1 face and V1 hair.\nBelow the shoulders both are\npixel-identical to the current V2.", fill=(230, 230, 230), font=fnt, spacing=10); S.save(O / f"sheet_faces_{v}.jpg", quality=90)
    (O / "faces_report.json").write_text(json.dumps(meta, indent=1)); print("FINAL", json.dumps(meta))
