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
             "Her hair is the same as in the second image: long, thick, dark brown, loose natural waves with volume, and soft curtain bangs parted in the middle, swept back along the temple and cheekbone, so the forehead is visible. No blunt fringe. Hair falls behind her shoulder.") + PHOTO
TOP_SIDE = ("Side view of a woman's plain royal blue bikini top. Make the first image a real photograph; the top is the same as in the second image: one smooth, opaque, lined full cup with a plain rounded scoop neckline without any notch or split, a wide strap running smoothly into the cup, and a plain under-band. Keep the outline exactly.") + PHOTO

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
    g = s.copy(); sk = np.array([196., 156., 134.]); g = over(g, poly([(500, 226), (502, 196), (511, 166), (530, 142), (575, 150), (604, 214), (592, 244), (560, 232), (528, 232)]), sk); hair = HAIR * b.wave(11) * 1.25
    hair = hair * .8; g = over(g, poly([(526, 134), (560, 122), (612, 168), (646, 290), (640, 360), (622, 330), (608, 268), (584, 214), (556, 172), (530, 150)], 3), hair); g = over(g, poly([(530, 134), (516, 146), (499, 178), (496, 204), (505, 184), (520, 160), (536, 146)], 2), hair)
    e = np.array([60., 46., 40.]); g = over(g, .8 * np.exp(-(((X - 528) / 20) ** 2 + ((Y - 226 + .15 * (X - 528)) / 3) ** 2)), e)                     # brow stays visible
    import cv2; z = np.zeros((H, W), np.uint8); z[525:645, 500:578] = 255; dark = binary_dilation((gaussian_filter(lum(s), 1) < 135) & (z > 0), iterations=5)       # stray front strands
    return cv2.inpaint(np.clip(g, 0, 255).astype(np.uint8), (dark * 255).astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(float)
HEAD_BOX, HEAD_SIZE = (400, 40, 896, 754), (800, 1152)
def head_mask(): return np.maximum(poly([(436, 50), (880, 50), (880, 745), (700, 745), (690, 610), (640, 520), (585, 430), (520, 415), (436, 400)], 6), poly([(502, 527), (576, 527), (576, 585), (502, 643)], 4))
VIEW34 = b.COMMON.replace("as in the second image, in the same room", "as in the second and third images, in the same room").replace("fine real skin texture, clear skin", "fine real skin texture, clear unblemished skin") + (
    "Natural 45 degree three-quarter view: her body, hips, shoulders and head are all turned halfway towards the window on the left, both eyes visible, looking calmly in the direction she faces. Same face as in the second image: same eyes, nose, lips, jaw. Long thick dark brown loose waves and soft curtain bangs parted in the middle, exactly as in the second image. "
    "The bikini top has a smooth rounded scoop neckline without notch or split. Both arms hang relaxed, slightly away from her torso.")
def guide_side_top(s):
    g = s.copy(); up = gaussian_filter(s, (6, 6, 0)); blue = (s[..., 2] - s[..., 0] > 45).astype(float); f = gaussian_filter(s * blue[..., None], (9, 9, 0)) / np.maximum(gaussian_filter(blue, 9), .02)[..., None]
    inside = binary_erosion(person(s), iterations=3); cup = poly([(434, 706), (448, 688), (470, 670), (498, 656), (528, 638), (548, 620), (590, 690), (592, 822), (520, 824), (470, 818), (438, 790), (424, 740)], 1.5) * inside; return over(g, cup, f), inside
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
        gt, ins = guide_side_top(S); cm = poly([(420, 720), (440, 684), (466, 658), (494, 644), (522, 628), (545, 606), (586, 690), (588, 822), (520, 826), (468, 822), (430, 795), (418, 745)], 2) * gaussian_filter(ins.astype(float), 1); Image.open(A / "front_K.png").convert("RGB").crop((390, 560, 830, 840)).resize((1024, 656), Image.LANCZOS).save(O / "ref_top.png")
        for n, sd, t in (("A", 2612921, .85), ("B", 2612922, .93)): crop_gen(O / f"sidetop_{n}.png", S, gt, cm, (376, 588, 648, 860), [O / "ref_top.png"], TOP_SIDE, sd, t, (1024, 1024))
        png(guide_34(P), O / "g_34.png")
        for n, sd, t in (("A", 2612931, .97), ("B", 2612932, .98), ("C", 2612933, .98), ("D", 2612934, .985), ("E", 2612935, 1.0)): gen(O / f"tq_{n}.png", VIEW34, [O / "g_34.png", A / "front_K.png", A / "side_C.png"], sd, t, O / "g_34.png")
        sh = Image.new("RGB", (2500, 1420)); sh.paste(Image.open(O / "plate.png").resize((280, 394)), (2210, 720))
        for i, n in enumerate("ABCDE"): sh.paste(Image.open(O / f"tq_{n}.png").resize((500, 704), Image.LANCZOS), (i * 500, 0))
        for i, n in enumerate("ABCD"): sh.paste(Image.open(O / f"sidehead_{n}.png").crop((400, 40, 896, 754)).resize((489, 704), Image.LANCZOS), (i * 495, 712))
        for i, n in enumerate("AB"): sh.paste(Image.open(O / f"sidetop_{n}.png").crop((376, 588, 648, 860)).resize((250, 250)), (1990 + i * 255, 1130))
        sh.save(O / "round1.jpg", quality=90); print("ROUND1_DONE")
