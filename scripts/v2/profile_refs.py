#!/usr/bin/env python3
"""Second profile round: one drawn outline (same nose, lips, chin and jaw for both sides) sets the pose; each side is generated on its own.
Vertical proportions come from the approved V2 front master (eye 244, nose base 304, mouth 333, chin 389, crown 71). Only the drawing is flipped, never a photo.
Identity images: V2 front master and the approved three-quarter reference of the same side. Limit 3 per side, 6 in total.   profile_refs.py guide|gen ROUND MASTER REFS OUT"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import splprep, splev
from scipy.ndimage import gaussian_filter
sys.path.insert(0, str(Path(__file__).parent))
W, H, K = 1024, 1280, 2
def curve(p, n=300, closed=False):
    p = np.array(p, float); t, _ = splprep(p.T, s=0, k=3, per=closed); return list(zip(*[c * K for c in splev(np.linspace(0, 1, n), t)]))
FRONT = [(352, 250), (322, 320), (308, 390), (301, 440), (300, 462), (309, 492), (309, 506), (292, 545), (266, 590), (244, 618), (240, 632), (248, 646), (270, 653), (291, 660), (291, 676), (278, 696), (276, 708), (292, 720), (283, 732), (284, 746), (303, 766), (300, 790), (300, 815), (314, 840), (345, 856)]
JAW = [(345, 856), (400, 848), (470, 822), (535, 782), (580, 725), (600, 650)]
def guide():
    im = Image.new("RGB", (W * K, H * K), (176, 175, 170)); d = ImageDraw.Draw(im); R = np.random.default_rng(3); HC = (42, 33, 29); SK = (206, 164, 142)
    P = lambda pts, c: d.polygon([(x * K, y * K) for x, y in pts], fill=c)
    back = curve([(560, 78), (760, 120), (900, 260), (940, 460), (945, 700), (965, 900), (930, 1080), (800, 1170), (660, 1120), (600, 1000), (590, 800), (540, 400)], closed=True); d.polygon(back, fill=HC)
    d.polygon(curve([(440, 800), (452, 900), (436, 985), (400, 1060), (356, 1150), (322, 1290)]) + [(900 * K, H * K), (850 * K, 1130 * K), (720 * K, 1010 * K), (640 * K, 900 * K), (610 * K, 740 * K)], fill=(190, 148, 126)); d.polygon(curve(FRONT) + curve(JAW, 80) + [(620 * K, 400 * K), (520 * K, 240 * K)], fill=SK)
    im = im.filter(ImageFilter.GaussianBlur(3)); sh = Image.new("L", im.size, 0); sd = ImageDraw.Draw(sh); sd.polygon(curve(JAW, 80) + [(600 * K, 860 * K), (470 * K, 930 * K), (430 * K, 900 * K)], fill=90); m0 = np.asarray(im).astype(int); m0 = (m0[..., 0] - m0[..., 2] > 25); im.paste((120, 84, 68), mask=Image.fromarray((np.asarray(sh.filter(ImageFilter.GaussianBlur(30))) * m0).astype(np.uint8))); d = ImageDraw.Draw(im)
    d.ellipse([588 * K, 520 * K, 640 * K, 652 * K], fill=(188, 140, 120)); d.line(curve([(314, 446), (345, 432), (385, 436), (428, 458)]), fill=(74, 56, 47), width=13 * K, joint="curve")
    P([(334, 512), (352, 496), (392, 508), (366, 524), (342, 525)], (226, 220, 214)); d.ellipse([338 * K, 497 * K, 356 * K, 524 * K], fill=(108, 116, 84)); d.ellipse([339 * K, 504 * K, 347 * K, 517 * K], fill=(20, 18, 16)); d.line(curve([(326, 506), (350, 492), (378, 500), (396, 511)]), fill=(38, 28, 25), width=5 * K)
    d.polygon(curve([(278, 696), (276, 708), (292, 720), (330, 721), (352, 720), (318, 705)], closed=True), fill=(182, 108, 100)); d.polygon(curve([(292, 721), (283, 732), (284, 746), (305, 748), (348, 722)], closed=True), fill=(192, 116, 108)); d.line([(290 * K, 720 * K), (356 * K, 720 * K)], fill=(120, 66, 62), width=2 * K); d.ellipse([268 * K, 638 * K, 288 * K, 648 * K], fill=(118, 72, 60)); d.arc([276 * K, 606 * K, 326 * K, 656 * K], 300, 80, fill=(168, 118, 98), width=3 * K)
    im = im.filter(ImageFilter.GaussianBlur(2.5)); d = ImageDraw.Draw(im)
    d.polygon(back, fill=HC); d.polygon(curve([(560, 640), (600, 760), (590, 900), (610, 1040), (690, 1130), (800, 1000), (760, 700)], closed=True), fill=HC); top = [(345, 262), (338, 215), (380, 150), (460, 98), (560, 74), (700, 98), (830, 190), (890, 330), (900, 480), (720, 640), (690, 820), (640, 800), (612, 690), (560, 640), (500, 560), (452, 480), (420, 400), (392, 330), (365, 290)]; d.polygon(curve(top, closed=True), fill=HC)       # crown and curtain bangs swept back, forehead edge stays visible
    for i in range(900):
        a = R.random(); m = R.uniform(.6, 1.75); c = tuple(int(v * m) for v in HC); w = int(R.uniform(1, 3.2) * K)
        if i < 230: x0 = 440 + 220 * a; pts = [(x0, 92 + 20 * abs(a - .5)), (380 + 330 * a, 190), (375 + 400 * a, 320), (440 + 360 * a, 470), (520 + 300 * a, 600), (600 + 240 * a, 720)]
        else: b = R.random(); lk = int(b * 9); e = 1010 + 170 * np.sin(np.pi * (.15 + .75 * b)) + R.uniform(-40, 30); y0 = 330 + 120 * abs(b - .6) + R.uniform(0, 120); pts = [(585 + 25 * (y - 500) / 600 * (b - .3) + 345 * b + (8 + 16 * min(1, max(0, (y - 560) / 200))) * np.sin(y / 62 + lk * 1.7) + 3 * np.sin(i + y / 90), y) for y in np.linspace(max(y0, 330 if b > .55 else 600), e, 9)]
        d.line(curve(pts, 60), fill=c, width=w, joint="curve")
    for i in range(26): a = R.random(); d.line(curve([(350 + 20 * a, 240), (340 + 34 * a, 300), (352 + 40 * a, 370), (385 + 50 * a, 440 + 10 * a)], 40), fill=HC, width=int(R.uniform(1, 3) * K))          # a few wispy bang strands
    P([(560, 1085), (600, 1070), (640, 1290), (596, 1290)], (34, 58, 160)); a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)).resize((W, H), Image.LANCZOS)).astype(float); xx = np.arange(W)[None, :, None]; a += 10 * (1 - xx / W) + gaussian_filter(R.normal(0, 1, (H, W)), 1)[..., None] * 6; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def soft_hair(im):
    """same face outline; hair and strap become a soft, uneven dark haze so that real hair is drawn"""
    a = np.asarray(im).astype(float); f = Image.new("L", (W * K, H * K), 0); ImageDraw.Draw(f).polygon([p for p in curve(FRONT) if p[1] > 392 * K] + curve(JAW, 80) + [(530 * K, 660 * K), (405 * K, 478 * K), (352 * K, 424 * K), (312 * K, 392 * K)], fill=255); f = np.asarray(f.resize((W, H), Image.LANCZOS)) / 255.
    R = np.random.default_rng(11); yy, xx = np.mgrid[0:H, 0:W].astype(float); n1, n2 = (gaussian_filter(R.normal(0, 1, (H, W)), 28) for _ in "ab"); dx, dy = 13 * n1 / n1.std(), 8 * n2 / n2.std(); far = np.clip((xx - 480) / 200, 0, 1) * np.clip((yy - 60) / 200, .25, 1)
    from scipy.ndimage import map_coordinates
    b = np.stack([map_coordinates(gaussian_filter(a[..., c], 9), [yy + dy * far, xx + dx * far], order=1, mode="nearest") for c in range(3)], -1); w = gaussian_filter(R.normal(0, 1, (H, W)), (34, 9)); dark = gaussian_filter((b @ [.3, .59, .11] < 95).astype(float), 5); b = b * (1 + .22 * dark * w / w.std())[..., None]
    f = gaussian_filter(f, 1.2)[..., None]; return Image.fromarray(np.clip(a * f + b * (1 - f), 0, 255).astype(np.uint8))
def silhouette():
    im = Image.new("L", (W * K, H * K), 0); ImageDraw.Draw(im).line(curve(FRONT) + curve(JAW, 80), fill=255, width=3 * K); return im.resize((W, H), Image.LANCZOS)
PROMPT = ("Turn the first image into a real photograph: a strict side view of a woman's head, exact 90 degree profile, nose pointing to the {0}. Keep the outline of the first image exactly: forehead, straight nose with a soft rounded tip, lips, rounded chin and jaw line. Only the near eye is visible; the far eye, far lashes and far brow are hidden. "
          "She is the woman of the second and third images: same green-hazel eye, natural brow, lips, cheek, ear and skin tone. She is 25 years old, fresh soft cheeks, smooth under-eye, even skin with fine natural pores, no moles. Calm closed mouth with a very slight smile. "
          "Dark brown hair in loose tousled waves; soft curtain bangs parted in the middle and swept back from the forehead along the temple, not a straight fringe. Head and shoulders, plain light grey wall, soft even daylight, royal blue strap. Photorealistic photograph, 85mm lens, true-to-life colour, no make-up change.")
HAIR = " The dark haze in the first image is only a placeholder: draw real hair there, long, thick and tousled with volume, exactly the hair of the second image, thousands of fine strands, loose irregular waves falling past the shoulder, soft wispy curtain bangs, a few flyaways. Clear skin in the same warm tone as the second image."
ROUNDS = {1: dict(start=.965, add=""), 2: dict(start=.975, add=HAIR, soft=True), 3: dict(start=dict(left=.967, right=.972), add=HAIR + " Hair reaches the upper chest. Strictly side-on, as in the first image: nothing of the far side of the face shows, no lashes beyond the bridge of the nose. Clear cheeks and nose without freckles.", soft=True)}
def main():
    cmd = sys.argv[1]; F, RF, O = (Path(p) for p in sys.argv[-3:]); O.mkdir(parents=True, exist_ok=True); g = guide(); GP = dict(left=O / "guide_left.png", right=O / "guide_right.png"); g.save(GP["left"]); g.transpose(Image.FLIP_LEFT_RIGHT).save(GP["right"])
    GS = dict(left=O / "guide_soft_left.png", right=O / "guide_soft_right.png"); q = soft_hair(g); q.save(GS["left"]); q.transpose(Image.FLIP_LEFT_RIGHT).save(GS["right"])
    if cmd != "gen": return
    import body3 as b
    assert hashlib.sha256(F.read_bytes()).hexdigest().startswith("f85f5e7d803e73fb"); n = int(sys.argv[2]); r = ROUNDS[n]; GP = GS if r.get("soft") else GP; led = O / "ledger.json"; L = json.loads(led.read_text()) if led.exists() else []; ps = []
    for i, s in enumerate(("left", "right")):
        name = f"{s}profile_{n + 3}"; ps += [GP[s], O / f"{name}.png"]
        if name in L: print("skip", name); continue
        assert len(L) < 6 and sum(x.startswith(s) for x in L) < 3, "generation limit reached"
        L.append(name); led.write_text(json.dumps(L)); refs = [GP[s], RF / f"{s}34_2.png", RF / "ref_face.png"]; b.gen(O / f"{name}.png", PROMPT.format(s) + r["add"], refs, 2615000 + n * 10 + i, start=r["start"][s] if isinstance(r["start"], dict) else r["start"], init=GP[s], w=W, h=H)
    S = Image.new("RGB", (4 * 644, 800)); [S.paste(Image.open(p).convert("RGB").resize((640, 800), Image.LANCZOS), (i * 644, 0)) for i, p in enumerate(ps)]; S.save(O / f"round{n}.jpg", quality=91); print("ROUND_DONE", n, "used", len(L), "of 6")
if __name__ == "__main__": main()
