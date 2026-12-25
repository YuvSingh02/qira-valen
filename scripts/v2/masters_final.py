#!/usr/bin/env python3
"""Assemble the four V2 masters: selected edits + one shared background + local colour and blemish repair. No generation here.   masters_final.py BODY3 MASTERS"""
import sys, json, hashlib
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_closing, binary_dilation, binary_erosion, distance_transform_edt as edt, gaussian_filter, label
import masters as M
from masters_spots import spots
from masters import rgb, lum, over, poly, person, png, ss, X, Y, W, H
A, O = Path(sys.argv[1]), Path(sys.argv[2]); D = O / "final"; D.mkdir(exist_ok=True); u8 = lambda a: np.clip(np.rint(a), 0, 255).astype(np.uint8); R = {}
nblur = lambda v, w, s: gaussian_filter(v * w[..., None], (s, s, 0)) / np.maximum(gaussian_filter(w, s), 1e-4)[..., None]
suit_of = lambda a: gaussian_filter((a[..., 2] - a[..., 0] > 42).astype(float), .8) > .4
twin = rgb(A / "twin.png"); c, K = M.b.canvas(twin.astype(np.uint8)); F = rgb(A / "front_K.png"); P = M.make_plate(F, c); png(P, D / "background_plate.png")

def lut(src, w, x, lo, hi):
    """colour by brightness learned from real pixels of the reference, applied to x"""
    l = lum(src)[w]; v = src[w]; bins = np.linspace(lo, hi, 14); mid, col = [], []
    for p, q in zip(bins[:-1], bins[1:]):
        k = (l >= p) & (l < q)
        if k.sum() > 60: mid.append((p + q) / 2); m = v[k].mean(0); col.append(m / max(m @ [.299, .587, .114], 1))
    t = lum(x); return t[..., None] * np.stack([np.interp(t, mid, np.array(col)[:, i]) for i in range(3)], -1)
CHEST = [(566, 505), (562, 520), (548, 543), (537, 560), (529, 575), (510, 602), (495, 619), (477, 639), (465, 657), (454, 670), (441, 685), (430, 702), (422, 721), (419, 740)]
def side():
    I, Q, T = (rgb(O / f"{n}.png") for n in ("sidehead_I", "sidehead_Q", "sidetop_L"))
    a = over(I, M.head_mask() * (1 - poly([(400, 440), (575, 440), (600, 540), (560, 760), (400, 760)], 5)), Q)
    # fabric stays from the approved side view; only the second cup edge is removed and the neckline becomes the front's scoop
    L0 = lum(a).astype(np.float32); th = cv2.morphologyEx(L0, cv2.MORPH_TOPHAT, np.ones((11, 11))); seam = (th > 5) & binary_erosion(suit_of(a), iterations=7) & (X > 421) & (X < 475) & (Y > 672) & (Y < 806) & (np.abs(X - (430 + .0040 * (Y - 735) ** 2)) < 13); z = binary_dilation(seam, iterations=3) & binary_erosion(suit_of(a), iterations=4)
    a = cv2.inpaint(u8(a), u8(z * 255.), 7, cv2.INPAINT_TELEA).astype(float); f = suit_of(a); sm = nblur(a, f.astype(float), 7); w = gaussian_filter((binary_dilation(z, iterations=7) & binary_erosion(f, iterations=4)).astype(float), 3); a = over(a, w * .8, sm)
    st = gaussian_filter((suit_of(T) & (X < 540) & (Y > 640) & (Y < 712) & (X > 440)).astype(float), 1.2) * ss((716 - Y) / 24) * ss((538 - X) / 22); a = over(a, st, lut(a, f & (Y > 700), T * .8, 30, 190))
    gapz = poly([(452, 668), (470, 655), (490, 648), (505, 640), (520, 636), (520, 650), (500, 664), (480, 676), (460, 690)], 1) * (1 - st) * binary_dilation((lum(a) < 135) | (a[..., 2] > a[..., 0] - 6), iterations=3); skin = np.array([213., 185., 169.]); a = over(a, np.clip(gaussian_filter(gapz, 2), 0, 1), skin); top = poly([(456, 671), (441, 684), (430, 700), (421, 720), (418, 741), (432, 748), (452, 730), (470, 712), (476, 690)], 1.2) * (lum(a) > 118) * (1 - gaussian_filter((a[..., 0] > a[..., 2] + 14).astype(float), 1) * (X > 460)); return over(a, gaussian_filter(top, 1), np.array([66., 86., 176.]))

def matte(a, name):
    """cut-out by GrabCut seeded from colour, plus fine hair strands by darkness"""
    s = gaussian_filter(a, (1, 1, 0)); wr = s[..., 0] - s[..., 2]; raw = ((wr > 24) | (wr < -40) | (lum(s) < 82)) & person(a); hull = binary_dilation(person(a), iterations=12); g = np.full((H, W), cv2.GC_BGD, np.uint8); g[hull] = cv2.GC_PR_BGD; g[person(a)] = cv2.GC_PR_FGD; g[person(a) & ~raw & (Y > 640)] = cv2.GC_PR_BGD; g[binary_erosion(raw, iterations=4)] = cv2.GC_FGD
    if name == "side": out = poly([(400, 480)] + CHEST[1:] + [(400, 740)], .1) > .5; g[out] = cv2.GC_BGD; ins = poly(CHEST + [(520, 690), (600, 640), (600, 505)], .1) > .5; g[ins & ~out] = cv2.GC_FGD
    if name == "front": g[(K > .9) & person(c)] = cv2.GC_FGD
    cv2.setRNGSeed(1); cv2.grabCut(u8(a), g, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK); m = (g & 1).astype(bool); l, n = label(m); k = np.bincount(l.ravel()); k[0] = 0; m = l == k.argmax(); l, n = label(~m); k = np.bincount(l.ravel()); m |= np.isin(l, np.where(k < 170)[0]) & ~m
    if name == "three_quarter": m &= ~((X < 376) & (Y > 915) & (Y < 1012) & (X < 376 - (Y - 960) * .12))
    m = np.where(Y > 760, gaussian_filter(m.astype(float), 2.6) > .5, m)
    al = np.clip(gaussian_filter(binary_erosion(m, iterations=1).astype(float), 1.1) * 1.05, 0, 1); hz = binary_dilation((lum(s) < 70) & m & (Y < 745), iterations=4) | (binary_dilation((lum(s) < 70) & m & (Y < 745), iterations=1)); reach = edt(~((lum(s) < 70) & m & (Y < 745))) < 55
    conf = ((edt(~m) > 6) & (lum(a) > 120)).astype(float); lw = nblur(a, conf, 16); h = np.clip((lum(lw) - 10 - lum(a)) / np.maximum(lum(lw) - 62, 20), 0, 1) * reach * (Y < 745) * ~m; h[(name == "side") & (X < 575) & (Y > 440)] = 0
    soft = m & binary_dilation(~m, iterations=5) & hz; al = np.where(soft, np.maximum(al, np.clip((lum(lw) - 6 - lum(a)) / 60, 0, 1)), al); return np.maximum(al, h * .9), m
def compose(a, name):
    al, m = matte(a, name); core = binary_erosion(m, iterations=2).astype(float); fg = np.where((al > .97)[..., None], a, np.where((gaussian_filter(core, 3) > .01)[..., None], nblur(a, core, 3), a)); dark = np.array([52., 41., 36.]); strand = (al > .02) & ~m; fg = np.where(strand[..., None] & (lum(a) < 170)[..., None], dark, fg)
    v = fg * al[..., None] + P * (1 - al[..., None])
    if name == "front": near = K * ss((60 - edt(~(person(c) & (K > .9)))) / 30); near = np.where((K > .999) & person(c), 1, near); v = v * (1 - near[..., None]) + a * near[..., None]
    return v

def repair(a, name):
    """blue spill on skin, small dark marks, fine grain. Face and hair are left alone; the front keeps every original pixel."""
    p = person(a); s = suit_of(a); hair = gaussian_filter(lum(a), 1) < 78; free = (1 - K) if name == "front" else np.ones((H, W)); body = p & ~s & ~hair & (Y > (470 if name != "front" else 480)); ns = ~binary_dilation(s, iterations=3)
    L = np.maximum(lum(a), 1)[..., None]; ch = a / L; wr = a[..., 0] - a[..., 2]; good = (body & (wr > 38) & ns).astype(float); ref = nblur(ch, good, 38); d = (ref[..., 0] - ref[..., 2]) - (ch[..., 0] - ch[..., 2])
    core = binary_erosion(matte(a, name)[1], iterations=2); k = gaussian_filter((np.clip((d - .045) / .09, 0, 1) * (body & core & (edt(~s) < 110) & ~binary_dilation(s, iterations=1))), 1.6) * free * core * (name == "front"); R[name] = {"blue_tint_pixels": int((k > .3).sum())}; a = a * (1 - k[..., None]) + L * ref * k[..., None]
    t = u8(gaussian_filter(lum(a), 1.6)); bh = cv2.morphologyEx(t, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))).astype(float); hands = (Y > 1085) & (Y < 1330) & ((np.abs(X - 612) > 262) if name != "side" else (X > 470) & (X < 610))
    okz = binary_erosion(core & body & ~binary_dilation(s, iterations=6), iterations=9) & ~hands & (free > .99); l, n = label(binary_dilation((bh > 8) & okz, iterations=1)); z = np.zeros((H, W), bool); cnt = 0
    for i, sl in enumerate(__import__("scipy.ndimage", fromlist=["x"]).find_objects(l), 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start; q = (l[sl] == i)
        if q.sum() <= 170 and max(h, w) <= 26: z[sl] |= q; cnt += 1
    a = np.where(binary_dilation(z, iterations=2)[..., None], cv2.inpaint(u8(a), u8(binary_dilation(z, iterations=2) * 255.), 4, cv2.INPAINT_TELEA).astype(float), a); R[name]["small_marks_removed"] = cnt; return a

def tone(a, ref, name):
    out = a; pa, pr = person(a), person(ref)
    for lab, f, cap in (("skin", lambda v, p: p & ~suit_of(v) & (v[..., 0] - v[..., 2] > 25) & (lum(v) > 110) & (Y > 860), .09), ("suit", lambda v, p: p & suit_of(v) & (Y > 640), .14)):
        g = np.clip(ref[f(ref, pr)].mean(0) / a[f(a, pa)].mean(0), 1 - cap, 1 + cap); R[name][f"{lab}_gain"] = [round(float(x), 3) for x in g]
        w = gaussian_filter((pa & (suit_of(a) if lab == "suit" else ~suit_of(a) & (gaussian_filter(lum(a), 1) > 70))).astype(float), 1.5); out = out * (1 + (g - 1) * w[..., None])
    return out

def grain(a, name, target):
    hf = lambda v: lum(v) - gaussian_filter(lum(v), 1.2); z = binary_erosion(person(a) & ~suit_of(a) & (lum(a) > 110) & (Y > 1000), iterations=8); have = float(hf(a)[z].std()); add = np.sqrt(max(target ** 2 - have ** 2, 0)); n = gaussian_filter(np.random.default_rng(7).normal(0, 1, (H, W)), .55); n = (n - gaussian_filter(n, 1.2)); n = n / n.std() * min(add, 1.8)
    w = person(a) * ((1 - K) if name == "front" else 1.); R[name].update(grain_before=round(have, 2), grain_target=round(target, 2)); return a + (n * w)[..., None]

sk = binary_erosion(person(c) & ~suit_of(c) & (lum(c) > 110) & (Y > 60) & (Y < 1200) & (np.abs(X - 612) > 240) & (Y > 600), iterations=8); target = float((lum(c) - gaussian_filter(lum(c), 1.2))[sk].std())
V = {"front": F, "three_quarter": rgb(O / "tqhead_C2.png"), "side": side(), "back": rgb(A / "back_C.png")}; ref = None
for n, a in V.items():
    b0 = person(a); a = repair(a, n); a = a if n == "front" else tone(a, ref, n); ref = a if n == "front" else ref; hw = gaussian_filter((person(a) & (gaussian_filter(lum(a), 1) < 95) & (Y < 745) & ((a[..., 2] - a[..., 0] < 22) | (Y < 430)) & ~(binary_dilation(suit_of(a), iterations=3) & (Y > 430))).astype(float), 1.2); a = a if n == "front" else over(a, hw * .55, lut(c, person(c) & (lum(c) < 110) & (K > .99), a * .92, 4, 110)); a = compose(grain(a, n, target), n); V[n] = u8(a); 
    if n == "side" and "--blend" in sys.argv:
        q = rgb(O / "blend_5.png"); fr = V["front"].astype(float); w = gaussian_filter((suit_of(q) & (X < 592) & (Y > 500) & (Y < 836)).astype(float), 1); V[n] = u8(over(q, w * .9, lut(fr, suit_of(fr) & (Y > 640) & (Y < 1200), q, 25, 190)))
    V[n], R[n]["small_dots_removed"] = spots(V[n].astype(float), n); f = D / f"QIRA_V2_master_{n}.png"; Image.fromarray(V[n]).save(f); b1 = person(V[n].astype(float)); R[n].update(sha256=hashlib.sha256(f.read_bytes()).hexdigest(), silhouette_change_pct=round(100 * (b0 ^ b1).sum() / b0.sum(), 2))
fc = np.rint(c).astype(int); kk = (K > .999) & person(c); R["front"].update(head_hair_max_diff_vs_twin=int(np.abs(V["front"].astype(int) - fc)[kk].max()), face_box_max_diff=int(np.abs(V["front"].astype(int) - fc)[190:400, 520:690].max()))
def width(a, y): r = person(a.astype(float))[y - 1:y + 2].all(0); l, n = label(r); i = l[612] if l[612] else l[np.where(r)[0][0]]; x = np.where(l == i)[0]; return int(x[-1] - x[0])
R["widths_before_after"] = {n: {k: [width(rgb(p), y), width(V[v], y)] for k, y in (("bust", 735), ("waist", 895), ("thigh", 1420))} for n, p, v in (("front", A / "front_K.png", "front"), ("side", A / "side_C.png", "side"), ("back", A / "back_C.png", "back"))}
(D / "report.json").write_text(json.dumps(R, indent=1)); c5 = Image.open(sys.argv[3]).convert("RGB"); ft = ImageFont.load_default(size=44)
base = Image.new("RGB", (W, H), (12, 12, 12)); base.paste(c5.resize((round(c5.width * .87), round(c5.height * .87)), Image.LANCZOS), (M.b.OX, M.b.OY)); S = Image.new("RGB", (5 * W + 48, H + 70), (12, 12, 12)); d = ImageDraw.Draw(S)
for i, (l, im) in enumerate((("ORIGINAL C5", base), ("1 FRONT", V["front"]), ("2 THREE-QUARTER", V["three_quarter"]), ("3 SIDE", V["side"]), ("4 BACK", V["back"]))): d.text((i * (W + 12) + 12, 10), l, fill=(255, 210, 0), font=ft); S.paste(im if isinstance(im, Image.Image) else Image.fromarray(im), (i * (W + 12), 70))

S.save(D / "sheet_V2_masters.jpg", quality=86)
Tl = lambda im, bx: im.crop(bx).resize((900, 1080), Image.LANCZOS); tiles = [("ORIGINAL C5", Tl(c5, (285, 0, 835, 660))), ("V2 FRONT", Tl(Image.fromarray(V["front"]), (386, 40, 865, 614))), ("V2 THREE-QUARTER", Tl(Image.fromarray(V["three_quarter"]), (400, 50, 879, 624))), ("V2 SIDE", Tl(Image.fromarray(V["side"]), (410, 60, 889, 634)))]
for n, l in (("19", "V1 approved, three-quarter (compare only)"), ("18", "V1 approved, profile (compare only)")): im = Image.open(O / f"yardstick/qira_{n}.png").convert("RGB"); w, h = im.size; k = min(w, h / 1.2); tiles.append((l, im.crop((int((w - k) / 2), 0, int((w + k) / 2), int(k * 1.2))).resize((900, 1080), Image.LANCZOS)))
S = Image.new("RGB", (3 * 912, 2 * 1140), (12, 12, 12)); d = ImageDraw.Draw(S); ft = ImageFont.load_default(size=36)
for i, (l, im) in enumerate(tiles): x, y = i % 3 * 912, i // 3 * 1140; d.text((x + 10, y + 8), l, fill=(255, 210, 0), font=ft); S.paste(im, (x, y + 54))
S.save(D / "sheet_V2_faces.jpg", quality=88); print("FINAL_DONE", json.dumps(R["front"])[:300], R["widths_before_after"])
