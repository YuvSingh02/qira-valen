#!/usr/bin/env python3
"""Qira V2 master references. Body proportions are approved and locked: masked, local edits on front_K / side_C / back_C plus one new three-quarter view.
Klein 4B, 4 steps, painted guides (body3.py). Fictional AI-generated adult, neutral pose, ordinary opaque swimwear.   masters.py STAGE IN OUT"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import binary_closing, binary_dilation, binary_erosion, binary_fill_holes, gaussian_filter, label
sys.path.insert(0, str(Path(__file__).parent)); import body3 as b
from body3 import W, H, CX, X, Y, ss, aa, prof, SKIN, HAIR, SUIT, LIT, png, gen
rgb = lambda p: np.asarray(Image.open(p).convert("RGB")).astype(float); lum = lambda a: a @ [.299, .587, .114]
def poly(pts, blur=2.0): im = Image.new("L", (W, H), 0); ImageDraw.Draw(im).polygon(pts, fill=255); return np.asarray(im.filter(ImageFilter.GaussianBlur(blur))) / 255.
over = lambda g, a, c: g * (1 - a[..., None]) + c * a[..., None]
def person(a):
    """person mask by colour against the neutral wall and window"""
    s = gaussian_filter(a, (1.5, 1.5, 0)); wr = s[..., 0] - s[..., 2]; m = (wr > 20) | (wr < -34) | (lum(s) < 88); m[:, :190] = 0; m = binary_closing(m, iterations=5); l, n = label(m); k = np.bincount(l.ravel()); k[0] = 0; return binary_fill_holes(l == k.argmax())
def crop_gen(out, img, guide, mask, box, refs, prompt, seed, start, size):
    """edit only `mask` inside `box` at higher resolution, then paste back. Everything else stays bit-identical."""
    out = Path(out); x0, y0, x1, y1 = box; T = out.parent / "tmp"; T.mkdir(exist_ok=True); q = lambda a: Image.fromarray(np.clip(a[y0:y1, x0:x1], 0, 255).astype(np.uint8)).resize(size, Image.LANCZOS)
    q(guide).save(T / f"{out.stem}_g.png"); hard = binary_dilation(mask > .04, iterations=8); q(hard * 255.).save(T / f"{out.stem}_m.png")
    gen(T / f"{out.stem}_r.png", prompt, [T / f"{out.stem}_g.png", *refs], seed, start, T / f"{out.stem}_g.png", T / f"{out.stem}_m.png", *size)
    r = img.copy(); r[y0:y1, x0:x1] = np.asarray(Image.open(T / f"{out.stem}_r.png").convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)); png(over(img, mask, r), out)
PHOTO = " Soft daylight from the window on the left, plain light grey wall. Photorealistic photograph, 50mm lens, true-to-life colour, fine natural skin texture, clear skin."
HEAD_SIDE = ("Turn the first image into a real photograph of the same woman as in the second image, seen in exact 90 degree left profile. Same nose, lips, chin, jaw, green-hazel eyes and natural brows as in the second image, calm closed mouth with a very slight smile. "
             "She is 25 years old with fresh, youthful, even skin. Her forehead is bare. Her hair is parted in the middle, and long wispy curtain bangs sweep back from the hairline along the temple down to the cheekbone, leaving the forehead uncovered. Long, thick, dark brown hair in loose natural waves with volume, falling behind her shoulder.") + PHOTO
TOP_SIDE = ("Side view of a woman's plain royal blue bikini top. Make the first image a real photograph; the top is the same as in the second image: one smooth, opaque, lined full cup with a plain rounded scoop neckline without any notch or split, a wide strap running smoothly into the cup, and a plain under-band. Keep the outline exactly.") + PHOTO

HEAD_34 = ("A real photograph of the same woman as in the second image, now in a three-quarter view facing left. Keep the pose, head angle and hair outline of the first image. Exactly the same face as in the second image: same green-hazel eyes, same straight nose, same lips, same cheeks, jaw and chin, natural brows, calm closed mouth with a very slight smile, looking in the direction she faces. "
           "She is 25 years old with fresh, youthful, even skin. Soft curtain bangs parted in the middle, long thick dark brown loose waves.") + PHOTO
def destrand(a):
    """remove stray dark hair bits in front of the chest (side view)"""
    import cv2; d = (lum(gaussian_filter(a, (1, 1, 0))) < 148) & (a[..., 0] > a[..., 2] - 4) & (Y > 520) & (Y < 662) & (X > 470) & (X < 566) & (X < 482 + (662 - Y) * .72); d = binary_dilation(d, iterations=5)
    return cv2.inpaint(np.clip(a, 0, 255).astype(np.uint8), (d * 255).astype(np.uint8), 7, cv2.INPAINT_TELEA).astype(float)
def hair_patch(a, c, pts, right=True, amt=.9, z=1.3, ys=250):
    """lay a clean lock of the twin's own waves (Krea pixels, one smooth scaled piece) over a hair region"""
    from scipy.ndimage import map_coordinates
    m = poly(pts, 12); inside = m > .5; rows = inside.any(1); xc = np.array([X[y][inside[y]].mean() if rows[y] else np.nan for y in range(H)]); xc = np.interp(np.arange(H), np.where(rows)[0], xc[rows]); xc = gaussian_filter(xc, 25)[:, None]
    sc = 748. if right else 478.; sx = sc + np.clip((X - xc) / z, -52, 52); sy = np.clip(315 + (Y - ys) / z, 315, 632); t = np.stack([map_coordinates(c[..., k], [sy, sx], order=1) for k in range(3)], -1); lt = gaussian_filter(lum(t), .8)
    old = lum(gaussian_filter(a, (2, 2, 0))); return over(a, m * amt * np.clip((105 - lt) / 35, 0, 1) * np.clip((130 - old) / 40, 0, 1), t)
def make_plate(F, c):
    """one shared background: the twin's own window, pillar and wall, with the person removed by smooth interpolation"""
    pm = binary_dilation(person(F), iterations=22); top = F.copy(); t = (ss((60 - Y) / 20) * (X < 392))[..., None]; top = top * (1 - t) + F[60:90].mean(0)[None] * t
    sm = np.zeros((H, W, 3)); w = (~pm & (X > 385)).astype(float)
    for sg in (12, 40, 110, 260): ww = gaussian_filter(w, sg); v = gaussian_filter(top * w[..., None], (sg, sg, 0)) / np.maximum(ww, 1e-6)[..., None]; k = np.clip(ww / .25, 0, 1)[..., None]; sm = v if sg == 12 else np.where(done > .999, sm, sm * done + v * (1 - done)); done = k if sg == 12 else np.maximum(done, k)
    sm = gaussian_filter(sm, (14, 14, 0)); base = sm[425:445].mean(0); fit = b.wall(c); ratio = gaussian_filter(fit[:, 760:800].mean(1), (10, 0)); ratio = ratio / ratio[470]; low = base[None] * np.where(Y[:, :1, None] > 470, ratio[:, None], 1); t = ss((Y - 380) / 120)[..., None]; wallp = sm * (1 - t) + low * t
    row = top[380:440].mean(0); left = top * (1 - ss((Y - 360) / 80)[..., None]) + row[None] * ss((Y - 360) / 80)[..., None]; m = ss((X - 186) / 16)[..., None]; left = F * (1 - m) * (Y[..., None] >= 60) + top * (1 - m) * (Y[..., None] < 60) + left * m
    m = ss((X - 384) / 30)[..., None]; P = left * (1 - m) + wallp * m; P = np.where((X < 186)[..., None], P, gaussian_filter(P, (3, 0, 0))); n = np.random.default_rng(4).normal(0, 1, (H, W)); n = gaussian_filter(n, .7); return np.clip(P + (n / n.std() * 2.2)[..., None], 0, 255)

def guide_34(c):
    """45 degree view, facing the window: approved front half-widths and side depths combined row by row"""
    g = c.copy(); dx = X - CX - 8; k = np.sqrt(.5)
    def put(al, col): nonlocal g; g = g * (1 - al[..., None]) + col * al[..., None]
    a = prof([(400, 60), (440, 80), (480, 180), (560, 178), (620, 178), (722, 192), (780, 184), (828, 170), (875, 149), (925, 155), (970, 180), (1020, 212), (1080, 242), (1140, 259), (1195, 264), (1711, 264)])
    fr = prof([(400, -40), (480, -58), (560, -88), (640, -112), (745, -128), (822, -118), (870, -108), (930, -102), (1000, -110), (1080, -114), (1180, -106), (1300, -120), (1450, -110), (1600, -88), (1711, -74)])
    bk = prof([(400, 52), (480, 88), (560, 106), (650, 108), (760, 86), (880, 56), (950, 78), (1040, 142), (1130, 174), (1190, 164), (1250, 128), (1300, 110), (1400, 98), (1600, 64), (1711, 70)])
    mid = (fr + bk) / 2 * k; hf = np.sqrt((a * k) ** 2 + ((bk - fr) / 2 * k) ** 2) * .97
    def arm(sg, f):
        ax = sg * k * prof([(480, 200), (560, 222), (700, 262), (850, 299), (1000, 328), (1120, 347), (1200, 357), (1300, 360)]) + f; aw = prof([(480, 14), (510, 42), (560, 46), (700, 41), (850, 36), (950, 37), (1050, 29), (1125, 23), (1180, 27), (1240, 26), (1275, 18), (1300, 6)]); put(aa(aw - np.abs(dx - ax)) * (Y > 480) * (Y < 1300), SKIN * LIT((dx - ax) / aw)[..., None])
    arm(-1, 10)
    half = prof([(1190, 128), (1260, 129), (1350, 124), (1450, 111), (1550, 97), (1640, 86), (1711, 80)]); off = prof([(1190, 124), (1350, 127), (1450, 118), (1550, 110), (1711, 104)])
    for sg in (-1, 1): cx = sg * off * k + mid; w = half * .95; u = (dx - cx) / w; put(aa(w - np.abs(dx - cx)) * (Y > 1185), SKIN * (LIT(u) * (.97 if sg < 0 else 1))[..., None] * (1 - .25 * np.exp(-((dx - cx + w) / 9) ** 2) * (sg > 0))[..., None])
    u = (dx - mid) / hf; sh = LIT(u); m = aa(hf - np.abs(dx - mid)) * (Y > 400) * (Y < 1215); nav = -62; sh *= 1 - .08 * np.exp(-((dx - nav) / 9) ** 2) * ((Y > 830) & (Y < 960)) - .3 * np.exp(-((dx - nav) / 4) ** 2 - ((Y - 975) / 7) ** 2)
    col = SKIN * sh[..., None]; te = 1032 + 14 * (1 - u ** 2); v = dx - (-72); le = np.where(v > 0, 1205 - 112 * np.clip(v / 190, 0, 1) ** .7 + 60 * np.clip((v - 190) / 120, 0, 1), 1205 - 100 * np.clip(-v / 125, 0, 1) ** .8); bot = aa(Y - te) * aa(le - Y); col = over(col, bot, SUIT * 1.05 * sh[..., None])
    keep = np.where(Y > 1190, bot, 1); put(m * keep, col)
    band = aa(15 - np.abs(Y - 806)) * m; put(band, SUIT * 1.0 * sh[..., None])
    for cx, rx in ((-140, 86), (-14, 104)):                                       # far, then near side of the full-cup top
        r = ((dx - cx) / rx) ** 2 + ((Y - 726) / 98) ** 2; dome = np.sqrt(np.clip(1 - r, 0, 1)); neck = 654 + 34 * np.clip(1 - np.abs(dx + 82) / 95, 0, 1); put(aa((1 - r) * 45), SKIN * (.70 + .36 * dome)[..., None]); put(aa((1 - r) * 45) * aa(Y - neck), SUIT * 1.05 * (.56 + .56 * dome)[..., None])
    for x0, x1 in ((-150, -118), (28, 40)): xs = x0 + (x1 - x0) * np.clip((680 - Y) / 190, 0, 1); put(aa(15 - np.abs(dx - xs)) * (Y > 492) * (Y < 690), SUIT * .95)
    put(aa(prof([(330, 55), (420, 58), (450, 84), (480, 130), (500, 150)]) - np.abs(dx - 4)) * (Y > 330) * (Y < 500), SKIN * .9); arm(1, 14)
    hp = [(0, 66), (-60, 78), (-104, 118), (-126, 190), (-132, 290), (-138, 390), (-150, 470), (-150, 560), (-128, 628), (-92, 632), (-74, 540), (-62, 440), (40, 420), (62, 520), (70, 625), (120, 645), (160, 600), (166, 500), (150, 400), (146, 280), (138, 180), (112, 112), (60, 76)]; x0 = CX + 8; put(poly([(x0 + p, q) for p, q in hp], 5), HAIR * b.wave(9) * 1.1)
    face = [(-22, 120), (-70, 150), (-96, 200), (-98, 240), (-104, 285), (-88, 345), (-58, 386), (-28, 392), (20, 360), (48, 300), (54, 220), (34, 150)]; put(poly([(x0 + p, q) for p, q in face], 3), SKIN * 1.02)
    for ex, ey, w, h2 in ((-74, 236, 13, 5), (-8, 236, 19, 6), (-72, 216, 17, 3), (-6, 214, 26, 3), (-52, 340, 26, 5)): put(.75 * np.exp(-(((dx - ex) / w) ** 2 + ((Y - ey) / h2) ** 2)), np.array([92., 62., 52.]))
    put(.35 * np.exp(-(((dx + 82) / 9) ** 2 + ((Y - 292) / 7) ** 2)), np.array([150., 100., 80.])); return b.finish(g)

def guide_side_head(s):
    """side head with a bare forehead and curtain bangs swept back to the cheekbone"""
    import cv2; g = s.copy(); sk = np.array([196., 156., 134.]); wallc = s[70:200, 415:455].mean((0, 1)); hair = HAIR * b.wave(11) * 1.05
    g = over(g, poly([(455, 50), (455, 227), (501, 227), (500, 205), (505, 178), (514, 152), (528, 128), (552, 104), (590, 84), (620, 60), (620, 50)], 1.5), wallc)
    g = over(g, poly([(499, 228), (499, 206), (504, 180), (513, 153), (528, 134), (552, 140), (582, 176), (606, 232), (600, 262), (572, 240), (530, 236)], 1.5), sk)
    g = over(g, poly([(524, 134), (540, 112), (580, 100), (640, 170), (668, 290), (664, 400), (640, 372), (628, 318), (610, 262), (590, 212), (566, 172), (544, 148)], 3), hair)
    e = np.array([66., 50., 43.]); g = over(g, .8 * np.exp(-(((X - 528) / 19) ** 2 + ((Y - 219 + .16 * (X - 528)) / 3.2) ** 2)), e)
    d = binary_dilation((gaussian_filter(lum(s), 1) < 140) & (s[..., 0] > s[..., 2] - 6) & (Y > 525) & (Y < 650) & (X > 500) & (X < 566) & (X < 500 + (650 - Y) * .75), iterations=5)
    return cv2.inpaint(np.clip(g, 0, 255).astype(np.uint8), (d * 255).astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(float)
HEAD_BOX, HEAD_SIZE = (400, 40, 896, 754), (800, 1152)
def head_mask(): return np.maximum(poly([(436, 50), (880, 50), (880, 745), (700, 745), (690, 610), (640, 520), (585, 430), (520, 415), (436, 400)], 6), poly([(500, 527), (570, 527), (556, 566), (506, 640), (496, 640)], 3))
VIEW34 = b.COMMON.replace("as in the second image, in the same room", "as in the second and third images, in the same room").replace("fine real skin texture, clear skin", "fine real skin texture, clear unblemished skin") + (
    "Natural 45 degree three-quarter view: her body, hips, shoulders and head are all turned halfway towards the window on the left, both eyes visible, looking calmly in the direction she faces. Same face as in the second image: same eyes, nose, lips, jaw. Long thick dark brown loose waves and soft curtain bangs parted in the middle, exactly as in the second image. "
    "The bikini top has a smooth rounded scoop neckline without notch or split. Both arms hang relaxed, slightly away from her torso.")
def guide_side_top(s):
    g = s.copy(); up = gaussian_filter(s, (6, 6, 0)); blue = (s[..., 2] - s[..., 0] > 45).astype(float); f = gaussian_filter(s * blue[..., None], (9, 9, 0)) / np.maximum(gaussian_filter(blue, 9), .02)[..., None]
    inside = binary_erosion(binary_closing(person(s), iterations=16), iterations=3); cup = poly([(428, 712), (437, 682), (452, 664), (476, 652), (502, 643), (528, 634), (548, 620), (590, 690), (592, 822), (520, 824), (470, 818), (438, 790), (424, 740)], 1.5) * inside; return over(g, cup, f), inside
if __name__ == "__main__":
    st, I, O = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); O.mkdir(parents=True, exist_ok=True)
    if st == "guides":
        S = rgb(I / "side_C.png"); png(guide_side_head(S), O / "g_side_head.png"); gt, ins = guide_side_top(S); png(gt, O / "g_side_top.png"); png(guide_34(rgb(I / "guide_side.png") * 0 + 170), O / "g_34.png")
        for v in ("front_K", "side_C", "back_C"): png(person(rgb(I / f"{v}.png")) * 255., O / f"person_{v}.png")
    if st == "round1":
        A = I; F, S, B = (rgb(A / f"{n}.png") for n in ("front_K", "side_C", "back_C")); twin = Image.open(A / "twin.png").convert("RGB"); twin.crop((250, 0, 850, 720)).resize((800, 960), Image.LANCZOS).save(O / "ref_head.png")
        c, K = b.canvas(np.asarray(twin)); pm = binary_dilation(person(F), iterations=16); r0 = b.room(c); a = gaussian_filter(pm.astype(float), 6); png(over(F, a, r0), O / "plate_init.png"); png(binary_dilation(pm, iterations=10) * 255., O / "plate_mask.png")
        gen(O / "plate_raw.png", "Photograph of an empty room corner: a plain light grey painted wall, a window with a white frame on the left, soft daylight. Nobody in the room, no objects.", [], 2612901, .85, O / "plate_init.png", O / "plate_mask.png"); P = over(F, gaussian_filter(binary_dilation(pm, iterations=2).astype(float), 5), rgb(O / "plate_raw.png")); png(P, O / "plate.png")
        g = guide_side_head(S); m = head_mask()
        for n, sd, t in (("A", 2612911, .95), ("B", 2612912, .97), ("C", 2612913, .97), ("D", 2612914, .985)): crop_gen(O / f"sidehead_{n}.png", S, g, m, HEAD_BOX, [O / "ref_head.png"], HEAD_SIDE, sd, t, HEAD_SIZE)
        gt, ins = guide_side_top(S); cm = poly([(418, 720), (430, 676), (448, 652), (474, 640), (500, 632), (522, 622), (545, 606), (586, 690), (588, 822), (520, 826), (468, 822), (430, 795), (418, 745)], 2) * gaussian_filter(ins.astype(float), 1); Image.open(A / "front_K.png").convert("RGB").crop((390, 560, 830, 840)).resize((1024, 656), Image.LANCZOS).save(O / "ref_top.png")
        for n, sd, t in (("A", 2612921, .85), ("B", 2612922, .93)): crop_gen(O / f"sidetop_{n}.png", S, gt, cm, (376, 588, 648, 860), [O / "ref_top.png"], TOP_SIDE, sd, t, (1024, 1024))
        png(guide_34(P), O / "g_34.png")
        for n, sd, t in (("A", 2612931, .97), ("B", 2612932, .98), ("C", 2612933, .98), ("D", 2612934, .985), ("E", 2612935, 1.0)): gen(O / f"tq_{n}.png", VIEW34, [O / "g_34.png", A / "front_K.png", A / "side_C.png"], sd, t, O / "g_34.png")
        sh = Image.new("RGB", (2500, 1420)); sh.paste(Image.open(O / "plate.png").resize((280, 394)), (2210, 720))
        for i, n in enumerate("ABCDE"): sh.paste(Image.open(O / f"tq_{n}.png").resize((500, 704), Image.LANCZOS), (i * 500, 0))
        for i, n in enumerate("ABCD"): sh.paste(Image.open(O / f"sidehead_{n}.png").crop((400, 40, 896, 754)).resize((489, 704), Image.LANCZOS), (i * 495, 712))
        for i, n in enumerate("AB"): sh.paste(Image.open(O / f"sidetop_{n}.png").crop((376, 588, 648, 860)).resize((250, 250)), (1990 + i * 255, 1130))
        sh.save(O / "round1.jpg", quality=90); print("ROUND1_DONE")
    if st == "round2":
        A = I; F, S = rgb(A / "front_K.png"), rgb(A / "side_C.png"); c, K = b.canvas(np.asarray(Image.open(A / "twin.png").convert("RGB"))); png(make_plate(F, c), O / "plate.png")
        fm = poly([(470, 110), (520, 66), (640, 60), (720, 110), (750, 240), (735, 400), (690, 440), (600, 440), (540, 425), (480, 380), (455, 260)], 9)
        for v in "BC":
            Q = rgb(O / f"tq_{v}.png")
            for i, (sd, t) in enumerate(((2612941, .88), (2612942, .94), (2612943, .97))): crop_gen(O / f"tqhead_{v}{i}.png", Q, Q, fm, HEAD_BOX, [O / "ref_head.png"], HEAD_34, sd, t, HEAD_SIZE)
        Image.open(O / "tq_C.png").crop((420, 50, 820, 530)).resize((800, 960), Image.LANCZOS).save(O / "ref_head34.png"); g = guide_side_head(S); m = head_mask()
        for n, sd, t, r in (("E", 2612951, .96, 1), ("F", 2612952, .97, 2), ("G", 2612953, .98, 2), ("H", 2612954, .98, 1), ("I", 2612955, .985, 2)): crop_gen(O / f"sidehead_{n}.png", S, g, m, HEAD_BOX, [O / "ref_head.png", O / "ref_head34.png"][:r], HEAD_SIDE, sd, t, HEAD_SIZE)
        gt, ins = guide_side_top(S); cm = poly([(418, 720), (430, 676), (448, 652), (474, 640), (500, 632), (522, 622), (545, 606), (586, 690), (588, 822), (520, 826), (468, 822), (430, 795), (418, 745)], 2) * gaussian_filter(ins.astype(float), 1)
        for n, sd, t in (("C", 2612961, .95), ("D", 2612962, .97), ("E", 2612963, .97)): crop_gen(O / f"sidetop_{n}.png", S, gt, cm, (376, 588, 648, 860), [O / "ref_top.png"], TOP_SIDE, sd, t, (1024, 1024))
        sh = Image.new("RGB", (2520, 1540)); hb = (400, 40, 896, 754)
        for i, n in enumerate(("B0", "B1", "B2", "C0", "C1", "C2")): sh.paste(Image.open(O / f"tqhead_{n}.png").crop((420, 40, 820, 540)).resize((415, 519), Image.LANCZOS), (i * 420, 0))
        for i, n in enumerate("EFGHI"): sh.paste(Image.open(O / f"sidehead_{n}.png").crop(hb).resize((415, 597), Image.LANCZOS), (i * 420, 525))
        for i, n in enumerate("CDE"): sh.paste(Image.open(O / f"sidetop_{n}.png").crop((376, 588, 648, 860)).resize((400, 400), Image.LANCZOS), (i * 420, 1130))
        sh.paste(Image.open(O / "plate.png").resize((412, 580)), (2105, 530)); sh.paste(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).crop(hb).resize((278, 400)), (1300, 1130))
        for i, n in enumerate(("18", "19")): im = Image.open(O / f"yardstick/qira_{n}.png").convert("RGB"); im.thumbnail((440, 410)); sh.paste(im, (1620 + i * 450, 1125))
        sh.save(O / "round2.jpg", quality=90); print("ROUND2_DONE")
    if st == "round3":
        A = I; S = destrand(rgb(A / "side_C.png")); png(S, O / "side_base.png"); c, K = b.canvas(np.asarray(Image.open(A / "twin.png").convert("RGB"))); hb = (400, 40, 896, 754)
        g = hair_patch(destrand(rgb(O / "sidehead_I.png")), c, [(590, 112), (650, 84), (745, 100), (812, 190), (842, 330), (852, 480), (866, 630), (808, 705), (750, 668), (712, 540), (664, 440), (640, 330), (622, 220)]); png(g, O / "g_side_hair.png"); m = head_mask()
        wav = HEAD_SIDE.replace("Long, thick, dark brown hair in loose natural waves with volume,", "Long, thick, dark brown hair with the same tousled, textured loose waves and volume as in the second image,")
        for n, sd, t in (("J", 2612971, .88), ("K", 2612972, .92), ("L", 2612973, .95), ("M", 2612974, .95)): crop_gen(O / f"sidehead_{n}.png", S, g, m, HEAD_BOX, [O / "ref_head.png"], wav, sd, t, HEAD_SIZE)
        Q = rgb(O / "tqhead_C2.png"); g3 = hair_patch(Q, c, [(640, 74), (705, 88), (770, 160), (806, 300), (818, 450), (828, 640), (775, 660), (716, 560), (706, 400), (692, 262), (662, 150)]); g3 = hair_patch(g3, c, [(470, 262), (500, 240), (516, 330), (524, 430), (516, 560), (470, 630), (436, 610), (462, 430)], False); png(g3, O / "g_34_hair.png")
        hm = poly([(420, 60), (700, 50), (800, 120), (850, 300), (855, 690), (730, 690), (690, 560), (640, 470), (560, 470), (530, 600), (450, 660), (415, 640)], 7); wv = HEAD_34.replace("long thick dark brown loose waves.", "long thick dark brown hair with the same tousled, textured loose waves and volume as in the second image.")
        for n, sd, t in (("0", 2612981, .86), ("1", 2612982, .90), ("2", 2612983, .94), ("3", 2612984, .94)): crop_gen(O / f"tqhair_{n}.png", Q, g3, hm, HEAD_BOX, [O / "ref_head.png"], wv, sd, t, HEAD_SIZE)
        gt, ins = guide_side_top(S); gt = over(gt, .5 * np.exp(-((Y - 789 - .0016 * (X - 540) ** 2) / 1.8) ** 2) * (X > 462) * (X < 592) * ins, gt * .6); cm = poly([(418, 720), (430, 676), (448, 652), (474, 640), (500, 632), (522, 622), (545, 606), (586, 690), (588, 824), (520, 828), (468, 824), (430, 795), (418, 745)], 2) * gaussian_filter(ins.astype(float), 1)
        for n, sd, t in (("F", 2612991, .96), ("G", 2612992, .965), ("H", 2612993, .965), ("I", 2612994, .97), ("J", 2612995, .97)): crop_gen(O / f"sidetop_{n}.png", S, gt, cm, (376, 588, 648, 860), [O / "ref_top.png"], TOP_SIDE.replace("a plain under-band.", "a plain under-band running along the very bottom edge of the top, exactly where the first image shows it."), sd, t, (1024, 1024))
        sh = Image.new("RGB", (2100, 1650))
        for i, n in enumerate("JKLM"): sh.paste(Image.open(O / f"sidehead_{n}.png").crop(hb).resize((415, 597), Image.LANCZOS), (i * 420, 0))
        for i, n in enumerate("0123"): sh.paste(Image.open(O / f"tqhair_{n}.png").crop(hb).resize((415, 597), Image.LANCZOS), (i * 420, 603))
        for i, p in enumerate(("g_side_hair", "g_34_hair")): sh.paste(Image.open(O / f"{p}.png").crop(hb).resize((415, 597), Image.LANCZOS), (1680, i * 603))
        for i, n in enumerate("FGHIJ"): sh.paste(Image.open(O / f"sidetop_{n}.png").crop((376, 588, 648, 860)).resize((415, 415), Image.LANCZOS), (i * 420, 1210))
        sh.save(O / "round3.jpg", quality=90); print("ROUND3_DONE")
    if st == "round4":
        A = I; S = rgb(O / "side_base.png"); c, K = b.canvas(np.asarray(Image.open(A / "twin.png").convert("RGB"))); hb = (400, 40, 896, 754)
        g = hair_patch(destrand(rgb(O / "sidehead_I.png")), c, [(640, 262), (820, 250), (842, 400), (850, 560), (856, 700), (780, 700), (735, 610), (690, 480), (650, 380)]); png(g, O / "g_side_hair.png"); m = head_mask()
        wav = HEAD_SIDE.replace("Long, thick, dark brown hair in loose natural waves with volume,", "Long, thick, dark brown hair with tousled, textured loose waves and natural volume, exactly the hair of the second image,")
        for n, sd, t in (("N", 2613001, .90), ("O", 2613002, .94), ("P", 2613003, .96), ("Q", 2613004, .97)): crop_gen(O / f"sidehead_{n}.png", S, g, m, HEAD_BOX, [O / "ref_head.png"], wav, sd, t, HEAD_SIZE)
        Q = rgb(O / "tqhead_C2.png"); g3 = hair_patch(Q, c, [(690, 290), (800, 280), (815, 420), (825, 650), (775, 664), (725, 580), (706, 430)]); g3 = hair_patch(g3, c, [(462, 290), (508, 280), (520, 400), (520, 540), (470, 640), (432, 620), (455, 440)], False, ys=270); png(g3, O / "g_34_hair.png")
        hm = np.maximum(poly([(655, 270), (800, 180), (850, 300), (855, 700), (730, 700), (690, 560), (672, 440)], 9), poly([(470, 240), (508, 240), (528, 340), (532, 460), (545, 540), (470, 670), (412, 640), (430, 420)], 9)); wv = HEAD_34.replace("long thick dark brown loose waves.", "long thick dark brown hair with tousled, textured loose waves and natural volume, exactly the hair of the second image.")
        for n, sd, t in (("4", 2613011, .90), ("5", 2613012, .94), ("6", 2613013, .96)): crop_gen(O / f"tqhair_{n}.png", Q, g3, hm, HEAD_BOX, [O / "ref_head.png"], wv, sd, t, HEAD_SIZE)
        import cv2; T = rgb(O / "sidetop_I.png"); blue = (T[..., 2] - T[..., 0] > 22) & (X > 484) & (X < 520) & (Y > 640) & (Y < 672) & (X < 484 + (672 - Y) * 1.6); T = cv2.inpaint(T.astype(np.uint8), (binary_dilation(blue, iterations=4) * 255).astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(float)
        F = rgb(A / "front_K.png"); fs = F[660:780, 480:740]; q = fs[(fs[..., 2] - fs[..., 0]) > 70].mean(0); q /= q @ [.299, .587, .114]; ins = binary_erosion(binary_closing(person(S), iterations=16), iterations=2); cup = gaussian_filter((((T[..., 2] - T[..., 0]) > 30) & ins & (X < 592) & (X > 410) & (Y > 600) & (Y < 830)).astype(float), 1); T = over(T, cup * .8, lum(T)[..., None] * q); png(T, O / "g_side_top.png")
        cm = poly([(418, 720), (430, 676), (448, 652), (474, 630), (500, 622), (522, 612), (545, 600), (586, 690), (588, 824), (520, 828), (468, 824), (430, 795), (418, 745)], 2) * gaussian_filter(ins.astype(float), 1)
        for n, sd, t in (("K", 2613021, .80), ("L", 2613022, .88), ("M", 2613023, .92), ("N", 2613024, .95)): crop_gen(O / f"sidetop_{n}.png", S, T, cm, (376, 588, 648, 860), [O / "ref_top.png"], TOP_SIDE, sd, t, (1024, 1024))
        sh = Image.new("RGB", (2100, 1650))
        for i, n in enumerate("NOPQ"): sh.paste(Image.open(O / f"sidehead_{n}.png").crop(hb).resize((415, 597), Image.LANCZOS), (i * 420, 0))
        for i, n in enumerate("456"): sh.paste(Image.open(O / f"tqhair_{n}.png").crop(hb).resize((415, 597), Image.LANCZOS), (i * 420, 603))
        sh.paste(Image.open(O / "tqhead_C2.png").crop(hb).resize((415, 597), Image.LANCZOS), (1260, 603))
        for i, p in enumerate(("g_side_hair", "g_34_hair")): sh.paste(Image.open(O / f"{p}.png").crop(hb).resize((415, 597), Image.LANCZOS), (1680, i * 603))
        for i, n in enumerate("KLMN"): sh.paste(Image.open(O / f"sidetop_{n}.png").crop((376, 588, 648, 860)).resize((415, 415), Image.LANCZOS), (i * 420, 1210))
        sh.save(O / "round4.jpg", quality=90); print("ROUND4_DONE")
    if st == "blend":                                                             # low-noise pass so the repaired neckline shares one texture
        S = rgb(O / "final/QIRA_V2_master_side.png"); box = (376, 512, 680, 848); im = []
        m = poly([(410, 748), (412, 716), (430, 684), (466, 640), (500, 600), (530, 560), (556, 520), (566, 520), (566, 560), (552, 610), (560, 640), (586, 690), (590, 700), (591, 818), (560, 828), (520, 829), (470, 829), (430, 800)], 3)
        pr = TOP_SIDE + " Smooth continuous natural skin on the upper chest, clean strap edge, fine matte swim fabric with soft natural folds under the arm."
        for i, (sd, v) in enumerate(((2613041, .90), (2613042, .93), (2613043, .95), (2613044, .96), (2613045, .97), (2613046, .97))): crop_gen(O / f"blend_{i}.png", S, S, m, box, [O / "ref_top.png"], pr, sd, v, (1024, 1136)); im.append(Image.open(O / f"blend_{i}.png").crop(box).resize((500, 553), Image.LANCZOS))
        sh = Image.new("RGB", (2000, 1110)); [sh.paste(q, (i % 4 * 500, i // 4 * 557)) for i, q in enumerate([Image.fromarray(S.astype(np.uint8)).crop(box).resize((500, 553), Image.LANCZOS), *im])]; sh.save(O / "blend.jpg", quality=92); print("BLEND_DONE")
