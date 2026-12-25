#!/usr/bin/env python3
"""V2 body references with FLUX.2 klein 4B at 4 steps from the Krea-only C5 twin (fictional AI-generated adult, neutral pose, opaque bikini).
A painted guide body fixes the proportions; the head, hair and neck of the twin are pasted back unchanged in the front view.
  body3.py guide TWIN OUT            canvas, guide, masks (CPU)
  body3.py front TWIN OUT            four front variants on ComfyUI :8388"""
import hashlib, json, shutil, sys, time, urllib.request, uuid
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.interpolate import PchipInterpolator as Pch
from scipy.ndimage import binary_dilation, gaussian_filter
S_ = .87; TWIN = "3693bcc401a435673d2232750ddf787aa33d5e7b336e4ba0f3ca97a7efc10e4a"; W, H, S, OX, OY, CX = 1216, 1712, .87, 138, 40, 612.
SUIT = np.array([38., 74., 160.]); ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); yy = np.arange(H, dtype=float); Y, X = np.mgrid[0:H, 0:W].astype(float)
prof = lambda k: Pch(*zip(*k), extrapolate=True)(np.clip(yy, k[0][0], k[-1][0]))[:, None]
aa = lambda d: np.clip(d + .5, 0, 1)                                       # signed distance (px inside) to soft edge

def canvas(src):
    """twin scaled onto a head-to-knees canvas; keep matte = original head, hair, neck and shoulders"""
    h, w = src.shape[:2]; nw, nh = round(w * S), round(h * S); s = np.asarray(Image.fromarray(src).resize((nw, nh), Image.LANCZOS))
    top = gaussian_filter(s[:10].astype(float).mean(0), (4, 0))[None] + np.random.default_rng(2).normal(0, 3, (OY, nw, 1)); s = np.concatenate([np.clip(top, 0, 255).astype(np.uint8), s]); c = np.pad(s, ((0, H - OY - nh), (OX, W - OX - nw), (0, 0)), mode="edge").astype(float)
    for z in (slice(0, OX + 3), slice(OX + nw - 3, W)): c[:, z] = gaussian_filter(c[:, z], (60, 2, 0))              # smooth side extension
    q = src.astype(float); luma = q @ [.299, .587, .114]; y, x = np.mgrid[0:h, 0:w].astype(float)
    hair = 1 - ss((gaussian_filter(luma, .6) - 72) / 34); low = ss((y - 648) / 16) * ss((x - 672) / 16); hair = hair * (1 - low) + low * (1 - ss((gaussian_filter(luma, .6) - 48) / 24)); far = ss((x - 728) / 20); hair = hair * (1 - far) + far * (1 - ss((gaussian_filter(luma, .6) - 40) / 22)); hair[692:] = 0; hair[:, :250] = 0; hair[:, 860:] = 0
    side = np.maximum(ss((x - 862) / 30), ss((238 - x) / 30)); k = np.maximum((1 - ss((y - 545) / 40)) * (1 - side) + (1 - ss((y - 330) / 220)) * side, hair); k = np.asarray(Image.fromarray((k * 255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS)) / 255.
    K = np.zeros((H, W)); K[OY:OY + nh, OX:OX + nw] = k; K[:OY] = 1; e = ss((X - OX - 4) / 24) * ss((OX + nw - 4 - X) / 110); K *= np.where(Y < 545 * S + OY + 40, np.maximum(e, 0), 1); return c, np.where(K < .01, 0, K)

def wall(c):
    """empty room: grey wall as a smooth colour fit of the twin's own wall, window frame continued downwards"""
    ok = ((X > 925) & (X < 1075) & (Y > 60) & (Y < 1230)) | ((X > 700) & (X < 1075) & (Y > 45) & (Y < 110)); u, v = (X - 700) / 500, (np.minimum(Y, 1200) - 700) / 600
    A = np.stack([np.ones_like(u), u, v, u * v, u * u, v * v], -1); u2 = np.maximum(u, 0); A2 = np.stack([np.ones_like(u), u2, v, u2 * v, u2 * u2, v * v], -1); w = np.stack([A2 @ np.linalg.lstsq(A[ok][::7], c[ok][::7, k], rcond=None)[0] for k in range(3)], -1)
    low = gaussian_filter(c[425:465].mean(0), (1, 0)); m = ss((X - 325) / 30)[..., None]; body = low[None] * (1 - m) + w * m          # window, pillar and shadow strip continue downwards
    e = ss((X - 960) / 100)[..., None]; up = c * (1 - e) + w * e; t = ss((Y - 400) / 65)[..., None]; return up * (1 - t) + body * t

def guide_front(c, K):
    g = wall(c)
    skin = np.array([205., 156., 126.]); lit = lambda u: .74 + .30 * np.sqrt(np.clip(1 - np.clip((u + .35) / 1.4, -1, 1) ** 2, 0, 1))
    def put(alpha, col): nonlocal g; g = g * (1 - alpha[..., None]) + col * alpha[..., None]
    dx = X - CX
    for sd in (-1, 1):                                                          # arms, slightly away from the body
        ax = prof([(480, 208), (560, 222), (700, 262), (850, 299), (1000, 328), (1120, 347), (1200, 357), (1300, 360)]); aw = prof([(480, 46), (560, 45), (700, 41), (850, 36), (950, 37), (1050, 29), (1125, 22), (1180, 26), (1240, 27), (1275, 20), (1300, 6)])
        u = (dx * sd - ax) / aw; put(aa(aw - np.abs(dx * sd - ax)) * (Y > 480) * (Y < 1300), skin * lit(u * sd)[..., None])
    hw = prof([(480, 190), (560, 178), (620, 178), (670, 192), (728, 213), (780, 206), (828, 178), (875, 149), (925, 155), (970, 180), (1020, 212), (1080, 242), (1140, 259), (1195, 264), (1260, 260), (1350, 250), (1450, 229), (1550, 207), (1640, 190), (1711, 183)])
    gap = prof([(1188, 0), (1200, 1), (1400, 2), (1470, 6), (1560, 13), (1640, 19), (1711, 23)]); m = aa(hw - np.abs(dx)) * (Y > 480); sh = lit(dx / hw)
    leg = np.where(Y > 1188, 1, 0); lu = (np.abs(dx) - (hw + gap) / 2) / ((hw - gap) / 2); shl = lit(np.where(dx < 0, -lu, lu)); t = ss((Y - 1150) / 120); sh = sh * (1 - t) + shl * t
    sh *= 1 - .10 * np.exp(-(dx / 9) ** 2) * ((Y > 800) & (Y < 960)) - .35 * np.exp(-(dx / 5) ** 2 - ((Y - 975) / 7) ** 2); col = skin * sh[..., None]
    # bust: two rounded forms; opaque top with wide straps and band
    bx, by, rx, ry = 101, 722, 108, 100; r = ((np.abs(dx) - bx) / rx) ** 2 + ((Y - by) / ry) ** 2; dome = np.sqrt(np.clip(1 - r, 0, 1)); bl = .56 + .56 * dome - .10 * ((Y - by) / ry) * (r < 1) - .05 * np.sign(dx) * 0
    under = np.exp(-((Y - (by + ry + 6)) / 13) ** 2) * (np.abs(dx) < 185); col *= (1 - .16 * under)[..., None]
    top = aa((1.02 - r) * 45) * (Y > 640 - .0 * dx); neck = 668 + 60 * (1 - (np.clip(np.abs(dx), 0, 120) / 120) ** 2); top *= aa(Y - neck + 28); band = aa(13 - np.abs(Y - 806 + .0008 * dx ** 2)) * m; strap = aa(15 - np.abs(np.abs(dx) - 128 - (640 - Y) * .06)) * (Y < 680) * (Y > 520)
    sut = np.maximum(np.maximum(top, band), np.maximum(strap, aa(48 - np.abs(Y - 770)) * (np.abs(dx) < 48))) * m; cs = SUIT * (bl if True else 1)[..., None] * 1.05; col = col * (1 - sut[..., None]) + cs * sut[..., None]
    # classic full-coverage bottoms
    te = 1028 + 26 * (1 - (dx / 240) ** 2); le = 1206 - 118 * np.clip((np.abs(dx) - 30) / 215, 0, 1) ** .62; bot = aa(Y - te) * aa(le - Y) * m; col = col * (1 - bot[..., None]) + (SUIT * sh[..., None] * 1.05) * bot[..., None]
    put(m * np.where((leg == 1), aa(np.abs(dx) - gap), 1), col); g = g * (1 - K[..., None]) + c * K[..., None]; n = np.random.default_rng(1).normal(0, 3, (H, W, 1)); g = np.where(K[..., None] < 1, gaussian_filter(g, (1.2, 1.2, 0)) + n, c); g = g * (1 - K[..., None]) + c * K[..., None]; return np.clip(g, 0, 255)

SKIN = np.array([205., 156., 126.]); HAIR = np.array([33., 25., 21.]); LIT = lambda u: .74 + .30 * np.sqrt(np.clip(1 - np.clip((u + .35) / 1.4, -1, 1) ** 2, 0, 1))
def finish(g): return np.clip(gaussian_filter(g, (1.2, 1.2, 0)) + np.random.default_rng(1).normal(0, 3, (H, W, 1)), 0, 255)
def room(c):
    """same room with nobody in it: rows above the shoulders are rebuilt from the wall as well"""
    w = gaussian_filter(wall(c)[:, 1000:], (25, 0, 0)).mean(1)[:, None]; g = wall(c); low = gaussian_filter(c[425:465].mean(0), (1, 0)); m = ss((X - 325) / 30)[..., None]
    fit = wall(c)[470:]; full = np.concatenate([np.repeat(gaussian_filter(fit[:1], (0, 8, 0)), 470, 0), fit]); full[:470] += (w[:470] - w[470])
    return np.where((X < 300)[..., None], g, low[None] * (1 - m) + full * m)
def wave(seed): n = gaussian_filter(np.random.default_rng(seed).normal(0, 1, (H, W)), (26, 5)); return (1 + .38 * n / n.std() * .6)[..., None]
def guide_back(c):
    g = room(c); dx = X - CX
    def put(al, col): nonlocal g; g = g * (1 - al[..., None]) + col * al[..., None]
    nk = prof([(330, 60), (400, 62), (440, 90), (470, 150), (500, 205), (540, 222)]); put(aa(nk - np.abs(dx)) * (Y > 330) * (Y < 541), SKIN * LIT(dx / nk)[..., None])
    for sd in (-1, 1):
        ax = prof([(480, 200), (560, 220), (700, 262), (850, 299), (1000, 328), (1120, 347), (1200, 357), (1300, 360)]); aw = prof([(480, 4), (492, 24), (515, 40), (560, 45), (700, 41), (850, 36), (950, 37), (1050, 29), (1125, 22), (1180, 26), (1240, 27), (1275, 20), (1300, 6)])
        u = (dx * sd - ax) / aw; put(aa(aw - np.abs(dx * sd - ax)) * (Y > 480) * (Y < 1300), SKIN * LIT(u * sd)[..., None])
    hw = prof([(480, 190), (560, 180), (650, 184), (722, 186), (780, 180), (828, 170), (875, 149), (925, 155), (970, 180), (1020, 212), (1080, 242), (1140, 259), (1195, 264), (1260, 260), (1350, 250), (1450, 229), (1550, 207), (1640, 190), (1711, 183)]); gap = prof([(1222, 0), (1240, 1), (1400, 2), (1470, 6), (1560, 13), (1640, 19), (1711, 23)])
    sh = LIT(dx / hw); lu = (np.abs(dx) - (hw + gap) / 2) / ((hw - gap) / 2); shl = LIT(np.where(dx < 0, -lu, lu)); t = ss((Y - 1200) / 60); sh = sh * (1 - t) + shl * t; sh *= 1 - .13 * np.exp(-(dx / 11) ** 2) * (Y > 600) * (Y < 1010)
    r = ((np.abs(dx) - 122) / 132) ** 2 + ((Y - 1118) / 112) ** 2; dome = .72 + .36 * np.sqrt(np.clip(1 - r, 0, 1)); sh = np.where(r < 1, .35 * sh + .65 * dome, sh); sh *= 1 - .20 * np.exp(-((Y - 1226 + .0009 * (np.abs(dx) - 115) ** 2) / 9) ** 2) * ss((225 - np.abs(dx)) / 60); sh = gaussian_filter(sh, 5)
    col = SKIN * sh[..., None]; m = aa(hw - np.abs(dx)) * (Y > 480) * np.where(Y > 1222, aa(np.abs(dx) - gap), 1); cloth = SUIT * 1.05 * sh[..., None]
    sut = np.maximum(aa(17 - np.abs(Y - 796)), aa(14 - np.abs(np.abs(dx) - 128)) * (Y > 500) * (Y < 796)); le = 1236 - 82 * np.clip((np.abs(dx) - 30) / 226, 0, 1) ** 1.5; sut = np.maximum(sut, aa(Y - 1028 - 14 * (1 - (dx / 240) ** 2)) * aa(le - Y)); put(m, col * (1 - sut[..., None]) + cloth * sut[..., None])
    hh = prof([(66, 8), (74, 50), (90, 84), (130, 122), (200, 146), (300, 166), (400, 186), (480, 200), (560, 200), (610, 182), (640, 140), (655, 60)]); e = 9 * np.sin(Y / 23) * ss((Y - 200) / 100); put(aa(hh + e - np.abs(dx - 4)) * (Y > 66) * (Y < 655), HAIR * wave(5) * (.8 + .5 * LIT(dx / hh))[..., None]); return finish(g)
def guide_side(c):
    g = room(c); dx = X - CX - 10
    def put(al, col): nonlocal g; g = g * (1 - al[..., None]) + col * al[..., None]
    fr = prof([(380, -40), (430, -44), (480, -58), (560, -92), (640, -140), (700, -190), (745, -214), (785, -200), (822, -140), (870, -108), (930, -102), (1000, -110), (1080, -114), (1180, -106), (1300, -120), (1450, -110), (1600, -88), (1711, -74)])
    bk = prof([(380, 50), (430, 58), (480, 88), (560, 106), (650, 108), (760, 86), (880, 56), (950, 78), (1040, 142), (1130, 174), (1190, 164), (1250, 128), (1300, 110), (1400, 98), (1600, 64), (1711, 70)])
    mid, hf = (fr + bk) / 2, (bk - fr) / 2; u = (dx - mid) / hf; sh = LIT(u); r = ((dx + 118) / 98) ** 2 + ((Y - 736) / 88) ** 2; sh = np.where(r < 1, .4 * sh + .6 * (.72 + .36 * np.sqrt(np.clip(1 - r, 0, 1))), sh)
    r2 = ((dx - 82) / 94) ** 2 + ((Y - 1122) / 104) ** 2; sh = np.where(r2 < 1, .4 * sh + .6 * (.70 + .34 * np.sqrt(np.clip(1 - r2, 0, 1))), sh); sh = gaussian_filter(sh, 6); col = SKIN * sh[..., None]; m = aa(np.minimum(dx - fr, bk - dx)) * (Y > 380); cloth = SUIT * 1.05 * sh[..., None]
    cup = aa((1.0 - ((dx + 118) / 108) ** 2 - ((Y - 742) / 92) ** 2) * 45); band = aa(17 - np.abs(Y - 803)); strap = aa(15 - np.abs(dx + 88 - (660 - Y) * .62)) * (Y > 470) * (Y < 680); le = np.where(u < 0, 1100 + 80 * np.clip(-u, 0, 1) ** 1.6, 1100 + 122 * np.clip(u, 0, 1) ** 1.2); bot = aa(Y - 1030) * aa(le - Y)
    sut = np.maximum(np.maximum(cup, band), np.maximum(strap, bot)); put(m, col * (1 - sut[..., None]) + cloth * sut[..., None])
    ax = prof([(478, 30), (560, 22), (700, 2), (880, -24), (1000, -26), (1130, -34), (1290, -52)]); aw = prof([(478, 26), (510, 46), (580, 50), (700, 42), (860, 37), (950, 38), (1060, 30), (1130, 23), (1190, 27), (1245, 24), (1290, 8)]); a = aa(aw - np.abs(dx - ax)) * (Y > 478) * (Y < 1290)
    halo = gaussian_filter(a, 7) * m; g *= (1 - .22 * halo * (1 - a))[..., None]; put(a, SKIN * LIT((dx - ax) / aw)[..., None])
    img = Image.new("L", (W, H), 0); d = ImageDraw.Draw(img); x0 = CX + 10                                           # head in true profile, facing the window
    d.polygon([(x0 + a, b) for a, b in ((-20, 90), (-88, 130), (-101, 175), (-104, 205), (-96, 226), (-108, 252), (-129, 283), (-127, 294), (-108, 301), (-106, 311), (-115, 322), (-108, 334), (-113, 346), (-101, 357), (-104, 376), (-92, 391), (-60, 392), (-24, 378), (-20, 440), (60, 440), (60, 120))], fill=255); face = np.asarray(img.filter(ImageFilter.GaussianBlur(1.5))) / 255.; put(face, SKIN * (.86 + .14 * ss((-dx + 0) / 120))[..., None])
    img = Image.new("L", (W, H), 0); d = ImageDraw.Draw(img); d.polygon([(x0 + a, b) for a, b in ((0, 66), (-50, 76), (-92, 112), (-108, 160), (-100, 196), (-72, 190), (-52, 230), (-46, 300), (-52, 380), (-70, 470), (-64, 560), (-30, 610), (20, 600), (60, 640), (120, 632), (150, 560), (152, 470), (146, 380), (150, 290), (142, 190), (108, 112), (56, 74))], fill=255)
    put(np.asarray(img.filter(ImageFilter.GaussianBlur(5))) / 255., HAIR * wave(7) * 1.1); return finish(g)

FRONT = ("Turn this into a real photograph. Keep the woman's face, long dark wavy hair with bangs, neck and shoulders exactly as they are, and keep the outline of her body exactly as in the reference. The painted body becomes a real, natural adult body: a visibly full, heavy, naturally rounded bust filling the top, a narrow defined waist, "
         "wide rounded hips and full thighs, with soft realistic anatomy. She stands upright and neutral, facing the camera, weight on both feet, arms relaxed and slightly away from her torso, seen from head to knees. She wears a plain solid royal blue two-piece bikini, opaque and lined: a supportive full-cup top without any cut-outs and with wide straps, and classic mid-rise full-coverage bottoms. "
         "Her skin has one even natural tone everywhere, matching her face and shoulders, warm light-tan, with fine real skin texture, clear skin. Soft daylight from the window on the left, plain light grey wall. Photorealistic photograph, 50mm lens, true-to-life colour.")
COMMON = ("Turn the first image into a real photograph of the same woman as in the second image, in the same room at the same distance. Keep the body outline, pose and framing exactly as in the first image. The painted body becomes a real, natural adult body: a full, naturally rounded bust, a narrow defined waist, wide rounded hips and full thighs, soft realistic anatomy. "
          "Neutral upright standing posture, weight on both feet, arms relaxed, seen from head to knees. She wears the same plain solid royal blue two-piece bikini as in the second image, opaque and lined, with wide straps and classic mid-rise full-coverage bottoms. Same warm light-tan skin tone, even everywhere, fine real skin texture, clear skin. Same soft daylight from the window on the left, same light grey wall. Photorealistic photograph, 50mm lens, true-to-life colour. ")
SIDE = COMMON + "True side view, exact 90 degree profile: her whole body and her face point to the left, towards the window. Her face is in pure profile with the same features as in the second image, bangs, calm closed mouth, only one eye visible. Long dark brown wavy hair falls behind her shoulder. One arm hangs at her side."
BACK = COMMON + "True rear view: she faces away from the camera, her back is to us, her face is not visible. Long dark brown wavy hair falls down her upper back to just below the shoulder blades. The back of the bikini top is a plain wide band with two straps, the bottoms fully cover the seat."
B = "http://127.0.0.1:8388"; COMFY = Path("/workspace/acfs-env/ComfyUI"); L = lambda n, k=0: [str(n), k]
J = lambda u, b=None: json.loads(urllib.request.urlopen(urllib.request.Request(B + u, json.dumps(b).encode() if b else None, {"Content-Type": "application/json"}), timeout=60).read())
def gen(out, prompt, refs, seed, start=1.0, init=None, mask=None, w=W, h=H):
    """one klein 4B image, always 4 steps. start<1 begins from `init` with that noise level, so its layout is followed."""
    d = COMFY / "input/qira_v2"; d.mkdir(exist_ok=True); names = {}
    for p in [*refs, *([init] if init else []), *([mask] if mask else [])]: n = hashlib.sha256(Path(p).read_bytes()).hexdigest()[:12] + ".png"; shutil.copy(p, d / n); names[str(p)] = "qira_v2/" + n
    P = {"1": ("UNETLoader", dict(unet_name="flux-2-klein-4b.safetensors", weight_dtype="default")), "4": ("VAELoader", dict(vae_name="flux2-vae.safetensors")), "7": ("CLIPLoader", dict(clip_name="qwen_3_4b.safetensors", type="flux2", device="default")), "8": ("CLIPTextEncode", dict(text=prompt, clip=L(7)))}; cond = L(8)
    for i, r in enumerate(refs): P[f"3{i}"] = ("LoadImage", dict(image=names[str(r)])); P[f"5{i}"] = ("VAEEncode", dict(pixels=L(f"3{i}"), vae=L(4))); P[f"9{i}"] = ("ReferenceLatent", dict(conditioning=cond, latent=L(f"5{i}"))); cond = L(f"9{i}")
    P["11"] = ("BasicGuider", dict(model=L(1), conditioning=cond)); P["12"] = ("KSamplerSelect", dict(sampler_name="euler")); P["14"] = ("RandomNoise", dict(noise_seed=seed))
    if start < 1: a = 1 / start - 1; mu = a and 1 / a; sg = [start, *[round(start * f, 4) for f in (.93, .80, .55)], 0]; P["13"] = ("ManualSigmas", dict(sigmas=", ".join(map(str, sg))))
    else: P["13"] = ("Flux2Scheduler", dict(steps=4, width=w, height=h))
    if init: P["60"] = ("LoadImage", dict(image=names[str(init)])); P["61"] = ("VAEEncode", dict(pixels=L(60), vae=L(4))); lat = L(61)
    else: P["61"] = ("EmptyFlux2LatentImage", dict(width=w, height=h, batch_size=1)); lat = L(61)
    if mask: P["15"] = ("LoadImageMask", dict(image=names[str(mask)], channel="red")); P["16"] = ("SetLatentNoiseMask", dict(samples=lat, mask=L(15))); lat = L(16)
    P["17"] = ("SamplerCustomAdvanced", dict(noise=L(14), guider=L(11), sampler=L(12), sigmas=L(13), latent_image=lat)); P["18"] = ("VAEDecode", dict(samples=L(17), vae=L(4))); P["22"] = ("SaveImage", dict(images=L(18), filename_prefix="qira_v2/b3"))
    P = {k: dict(class_type=a, inputs=b) for k, (a, b) in P.items()}; t = time.time()
    try: pid = J("/prompt", dict(prompt=P, client_id=str(uuid.uuid4())))["prompt_id"]
    except urllib.error.HTTPError as e: sys.exit("REJECTED " + e.read().decode()[:1500])
    while True:
        r = J(f"/history/{pid}")
        if pid in r and r[pid].get("status", {}).get("completed") is not None: break
        time.sleep(.5)
    assert r[pid]["status"]["status_str"] == "success", str(r[pid]["status"])[:1500]; o = r[pid]["outputs"]["22"]["images"][0]; shutil.copy(COMFY / "output" / o["subfolder"] / o["filename"], out)
    Path(out).with_suffix(".json").write_text(json.dumps(dict(seconds=round(time.time() - t, 1), seed=seed, start=start, refs=[Path(r).name for r in refs], prompt=prompt, graph=P), indent=1)); print("GEN", Path(out).name, round(time.time() - t, 1), "s", flush=True)
png = lambda a, p: Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8)).save(p)
def prep(twin, O):
    c, K = canvas(np.asarray(Image.open(twin).convert("RGB"))); png(guide_side(c), O / "guide_side.png"); png(guide_back(c), O / "guide_back.png"); png(c, O / "canvas.png"); png(K * 255, O / "keep.png"); g = guide_front(c, K); png(g, O / "guide_front.png")
    solid = K > .98; m = binary_dilation(~solid & (Y > 480 - 0 * X), iterations=10) | (X < OX + 30) | (X > OX + 916); png(m * 255., O / "mask_front.png"); return c, K
if __name__ == "__main__":
    cmd, twin, O = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); O.mkdir(parents=True, exist_ok=True)
    if cmd != "guide": assert hashlib.sha256(twin.read_bytes()).hexdigest() == TWIN, "not the Krea-only twin"
    c, K = prep(twin, O)
    if cmd == "front":
        G, C, M = O / "guide_front.png", O / "canvas.png", O / "mask_front.png"
        P2 = FRONT.replace("Turn this into a real photograph.", "Make this a sharp, real photograph with crisp natural skin and fabric detail.")
        def comp(n): r = np.asarray(Image.open(O / f"front_{n}_raw.png").convert("RGB")).astype(float); png(r * (1 - K[..., None]) + c * K[..., None], O / f"front_{n}.png")
        for n, seed in (("J", 2612802), ("K", 2612811), ("L", 2612812), ("M", 2612813)): gen(O / f"front_{n}_raw.png", FRONT, [G, C], seed, .97, G, M); comp(n)
        sh = Image.new("RGB", (4 * 608, 856)); [sh.paste(Image.open(p).resize((608, 856), Image.LANCZOS), (i * 608, 0)) for i, p in enumerate(sorted(q for q in O.glob("front_[J-M].png") if not q.stem.endswith("raw")))]; sh.save(O / "front_variants3.jpg", quality=92); print("FRONT_DONE")
    if cmd == "views":                                                          # after the front passed: views <front letter>
        F = O / f"front_{sys.argv[4]}.png"
        for v, pr in (("side", SIDE), ("back", BACK)):
            G = O / f"guide_{v}.png"; [gen(O / f"{v}_{n}.png", pr, [G, F], sd, st, G) for n, sd, st in (("A", 2612821, .97), ("B", 2612822, .97), ("C", 2612823, .98), ("D", 2612824, 1.0))]
            sh = Image.new("RGB", (4 * 608, 856)); [sh.paste(Image.open(O / f"{v}_{n}.png").resize((608, 856), Image.LANCZOS), (i * 608, 0)) for i, n in enumerate("ABCD")]; sh.save(O / f"{v}_variants.jpg", quality=90)
        print("VIEWS_DONE")
    if cmd == "sheet":                                                          # sheet C5.png front side back
        c5 = Image.open(sys.argv[4]).convert("RGB"); F = ImageFont.load_default(size=44); S = Image.new("RGB", (4 * W + 36, H + 70), (12, 12, 12)); d = ImageDraw.Draw(S)
        base = Image.new("RGB", (W, H), (12, 12, 12)); base.paste(c5.resize((round(c5.width * S_), round(c5.height * S_)), Image.LANCZOS), (OX, OY)); res = {}
        for i, (l, im) in enumerate((("ORIGINAL C5 (same scale)", base), *((n, Image.open(O / f"{p}.png").convert("RGB")) for n, p in zip(("FRONT", "SIDE", "BACK"), sys.argv[5:8])))):
            d.text((i * (W + 12) + 12, 10), l, fill=(255, 210, 0), font=F); S.paste(im, (i * (W + 12), 70))
        S.save(O / "sheet_C5_front_side_back.jpg", quality=88); fr = np.asarray(Image.open(O / f"{sys.argv[5]}.png").convert("RGB")).astype(int); q = np.rint(c).astype(int); face = np.s_[190:400, 520:690]
        res = {"face_box_max_diff_vs_twin": int(np.abs(fr - q)[face].max()), "head_hair_max_diff_vs_twin": int(np.abs(fr - q)[K > .999].max()), "selected": sys.argv[5:8]}
        for p, n in zip(sys.argv[5:8], ("front", "side", "back")): shutil.copy(O / f"{p}.png", O / f"QIRA_V2_candidate_{n}.png")
        (O / "selection.json").write_text(json.dumps(res, indent=1)); print("SHEET_DONE", res)
