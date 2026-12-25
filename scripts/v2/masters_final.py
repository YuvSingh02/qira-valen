#!/usr/bin/env python3
"""Assemble the four V2 masters: selected edits + one shared background + local colour and blemish repair. No generation here.   masters_final.py BODY3 MASTERS"""
import sys, json, hashlib
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_closing, binary_dilation, binary_erosion, distance_transform_edt as edt, gaussian_filter, label
import masters as M
from masters import rgb, lum, over, poly, person, png, ss, X, Y, W, H
A, O = Path(sys.argv[1]), Path(sys.argv[2]); D = O / "final"; D.mkdir(exist_ok=True); u8 = lambda a: np.clip(np.rint(a), 0, 255).astype(np.uint8); R = {}
nblur = lambda v, w, s: gaussian_filter(v * w[..., None], (s, s, 0)) / np.maximum(gaussian_filter(w, s), 1e-4)[..., None]
suit_of = lambda a: gaussian_filter((a[..., 2] - a[..., 0] > 42).astype(float), .8) > .4
twin = rgb(A / "twin.png"); c, K = M.b.canvas(twin.astype(np.uint8)); F = rgb(A / "front_K.png"); P = M.make_plate(F, c); png(P, D / "background_plate.png")

def side():
    S = rgb(O / "side_base.png"); m = M.head_mask() * (1 - poly([(400, 470), (572, 470), (596, 540), (560, 760), (400, 760)], 5)); a = over(S, m, rgb(O / "sidehead_Q.png"))
    T = rgb(O / "sidetop_L.png"); fr = (T[..., 2] - T[..., 0] > 14) & (X > 466) & (X < 508) & (Y > 644) & (Y < 664) & (Y < 672 - (X - 466) * .5); T = cv2.inpaint(u8(T), u8(binary_dilation(fr, iterations=4) * 255.), 6, cv2.INPAINT_TELEA).astype(float)
    f, ins = M.guide_side_top(S); f = gaussian_filter(f, (10, 10, 0)); t = lum(T); line = cv2.morphologyEx(t.astype(np.float32), cv2.MORPH_CLOSE, np.ones((9, 9))) - t; t = t + .55 * np.clip(line, 0, 60) * (Y > 770) * (Y < 812)
    st = gaussian_filter((suit_of(T) & (X < 591) & (Y > 600) & (Y < 832)).astype(float), 1); T = over(T, st, t[..., None] * (f / np.maximum(lum(f), 1)[..., None]))
    box = poly([(408, 610), (560, 596), (590, 690), (591, 832), (408, 832)], 2); return over(a, box, T)

def repair(a, name):
    """blue spill on skin, small dark marks, fine grain. Face and hair are left alone; the front keeps every original pixel."""
    p = person(a); s = suit_of(a); hair = gaussian_filter(lum(a), 1) < 78; free = (1 - K) if name == "front" else np.ones((H, W)); body = p & ~s & ~hair & (Y > (470 if name != "front" else 480)); ns = ~binary_dilation(s, iterations=3)
    L = np.maximum(lum(a), 1)[..., None]; ch = a / L; wr = a[..., 0] - a[..., 2]; good = (body & (wr > 38) & ns).astype(float); ref = nblur(ch, good, 38); d = (ref[..., 0] - ref[..., 2]) - (ch[..., 0] - ch[..., 2])
    k = gaussian_filter((np.clip((d - .10) / .14, 0, 1) * (body & ~binary_dilation(s, iterations=1))), 1.6) * free; R[name] = {"blue_tint_pixels": int((k > .3).sum())}; a = a * (1 - k[..., None]) + L * ref * k[..., None]
    t = u8(gaussian_filter(lum(a), 1.6)); bh = cv2.morphologyEx(t, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))).astype(float); hands = (Y > 1085) & (Y < 1330) & ((np.abs(X - 612) > 262) if name != "side" else (X > 470) & (X < 610))
    okz = binary_erosion(body & ~binary_dilation(s, iterations=6), iterations=9) & ~hands & (free > .99); l, n = label(binary_dilation((bh > 8) & okz, iterations=1)); z = np.zeros((H, W), bool); cnt = 0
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

def compose(a, name):
    """person stays; everything beyond a narrow ring becomes the shared plate, with the ring's wall tone matched to it"""
    p = person(a); d = edt(~p); haz = (Y < 730) & (name != "front") | (Y < 640); rad = gaussian_filter(np.where(haz, 52., 13.), (12, 0)); near = np.clip(d / 3, 0, 1)
    conf = ((d > 5) & (lum(a) > 105) & (np.abs(a[..., 0] - a[..., 2]) < 26)).astype(float); q = nblur(P / np.maximum(a, 1), conf, 9); q = np.where((gaussian_filter(conf, 9) > .02)[..., None], q, 1); q = np.clip(q, .75, 1.3)
    if name == "front": q = q * (1 - K[..., None]) + K[..., None]
    v = a * (1 + (q - 1) * near[..., None]); w = ss((d - rad * .45) / (rad * .55)); return v * (1 - w[..., None]) + P * w[..., None]

def grain(a, name, target):
    hf = lambda v: lum(v) - gaussian_filter(lum(v), 1.2); z = binary_erosion(person(a) & ~suit_of(a) & (lum(a) > 110) & (Y > 1000), iterations=8); have = float(hf(a)[z].std()); add = np.sqrt(max(target ** 2 - have ** 2, 0)); n = gaussian_filter(np.random.default_rng(7).normal(0, 1, (H, W)), .55); n = (n - gaussian_filter(n, 1.2)); n = n / n.std() * min(add, 1.8)
    w = person(a) * ((1 - K) if name == "front" else 1.); R[name].update(grain_before=round(have, 2), grain_target=round(target, 2)); return a + (n * w)[..., None]

sk = binary_erosion(person(c) & ~suit_of(c) & (lum(c) > 110) & (Y > 60) & (Y < 1200) & (np.abs(X - 612) > 240) & (Y > 600), iterations=8); target = float((lum(c) - gaussian_filter(lum(c), 1.2))[sk].std())
V = {"front": F, "three_quarter": rgb(O / "tqhead_C2.png"), "side": side(), "back": rgb(A / "back_C.png")}; ref = None
for n, a in V.items():
    b0 = person(a); a = repair(a, n); a = a if n == "front" else tone(a, ref, n); ref = a if n == "front" else ref; a = compose(grain(a, n, target), n); V[n] = u8(a); f = D / f"QIRA_V2_master_{n}.png"; Image.fromarray(V[n]).save(f); b1 = person(V[n].astype(float)); R[n].update(sha256=hashlib.sha256(f.read_bytes()).hexdigest(), silhouette_change_pct=round(100 * (b0 ^ b1).sum() / b0.sum(), 2))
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
