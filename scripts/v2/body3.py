#!/usr/bin/env python3
"""V2 body references with FLUX.2 klein 4B at 4 steps from the Krea-only C5 twin (fictional AI-generated adult, neutral pose, opaque bikini).
A painted guide body fixes the proportions; the head, hair and neck of the twin are pasted back unchanged in the front view.
  body3.py guide TWIN OUT            canvas, guide, masks (CPU)
  body3.py front TWIN OUT            four front variants on ComfyUI :8388"""
import hashlib, json, shutil, sys, time, urllib.request, uuid
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import PchipInterpolator as Pch
from scipy.ndimage import binary_dilation, gaussian_filter
TWIN = "3693bcc401a435673d2232750ddf787aa33d5e7b336e4ba0f3ca97a7efc10e4a"; W, H, S, OX, OY, CX = 1216, 1712, .87, 138, 40, 612.
SUIT = np.array([38., 74., 160.]); ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); yy = np.arange(H, dtype=float); Y, X = np.mgrid[0:H, 0:W].astype(float)
prof = lambda k: Pch(*zip(*k), extrapolate=True)(np.clip(yy, k[0][0], k[-1][0]))[:, None]
aa = lambda d: np.clip(d + .5, 0, 1)                                       # signed distance (px inside) to soft edge

def canvas(src):
    """twin scaled onto a head-to-knees canvas; keep matte = original head, hair, neck and shoulders"""
    h, w = src.shape[:2]; nw, nh = round(w * S), round(h * S); s = np.asarray(Image.fromarray(src).resize((nw, nh), Image.LANCZOS))
    s = np.pad(s, ((OY, 0), (0, 0), (0, 0)), mode="reflect"); c = np.pad(s, ((0, H - OY - nh), (OX, W - OX - nw), (0, 0)), mode="edge").astype(float)
    for z in (slice(0, OX + 3), slice(OX + nw - 3, W)): c[:, z] = gaussian_filter(c[:, z], (60, 2, 0))              # smooth side extension
    q = src.astype(float); luma = q @ [.299, .587, .114]; y, x = np.mgrid[0:h, 0:w].astype(float)
    hair = 1 - ss((gaussian_filter(luma, .6) - 72) / 34); low = ss((y - 648) / 16) * ss((x - 672) / 16); hair = hair * (1 - low) + low * (1 - ss((gaussian_filter(luma, .6) - 48) / 24)); far = ss((x - 728) / 20); hair = hair * (1 - far) + far * (1 - ss((gaussian_filter(luma, .6) - 40) / 22)); hair[692:] = 0; hair[:, :250] = 0; hair[:, 860:] = 0
    k = np.maximum(1 - ss((y - 545) / 40), hair); k = np.asarray(Image.fromarray((k * 255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS)) / 255.
    K = np.zeros((H, W)); K[OY:OY + nh, OX:OX + nw] = k; K[:OY] = 1; e = ss((X - OX - 4) / 24) * ss((OX + nw - 4 - X) / 24); K *= np.where(Y < 545 * S + OY + 40, np.maximum(e, 0), 1); return c, np.where(K < .01, 0, K)

def wall(c):
    """empty room: grey wall as a smooth colour fit of the twin's own wall, window frame continued downwards"""
    ok = ((X > 925) & (X < 1075) & (Y > 60) & (Y < 1230)) | ((X > 700) & (X < 1075) & (Y > 45) & (Y < 110)); u, v = (X - 700) / 500, (np.minimum(Y, 1200) - 700) / 600
    A = np.stack([np.ones_like(u), u, v, u * v, u * u, v * v], -1); u2 = np.maximum(u, -.6); A2 = np.stack([np.ones_like(u), u2, v, u2 * v, u2 * u2, v * v], -1); w = np.stack([A2 @ np.linalg.lstsq(A[ok][::7], c[ok][::7, k], rcond=None)[0] for k in range(3)], -1)
    low = gaussian_filter(c[960:1000].mean(0), (1, 0)); t = ss((Y - 900) / 100)[..., None]; win = c * (1 - t) + low[None] * t; m = ss((X - 262) / 26)[..., None]; body = win * (1 - m) + w * m
    e = ss((X - 1040) / 40)[..., None]; up = c * (1 - e) + w * e; t = ss((Y - 430) / 70)[..., None]; return up * (1 - t) + body * t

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
    sut = np.maximum(np.maximum(top, band), np.maximum(strap, aa(24 - np.abs(Y - 756)) * (np.abs(dx) < 40))) * m; cs = SUIT * (bl if True else 1)[..., None] * 1.05; col = col * (1 - sut[..., None]) + cs * sut[..., None]
    # classic full-coverage bottoms
    te = 1028 + 26 * (1 - (dx / 240) ** 2); le = 1206 - 118 * np.clip((np.abs(dx) - 30) / 215, 0, 1) ** .62; bot = aa(Y - te) * aa(le - Y) * m; col = col * (1 - bot[..., None]) + (SUIT * sh[..., None] * 1.05) * bot[..., None]
    put(m * np.where((leg == 1), aa(np.abs(dx) - gap), 1), col); g = g * (1 - K[..., None]) + c * K[..., None]; n = np.random.default_rng(1).normal(0, 3, (H, W, 1)); g = np.where(K[..., None] < 1, gaussian_filter(g, (1.2, 1.2, 0)) + n, c); g = g * (1 - K[..., None]) + c * K[..., None]; return np.clip(g, 0, 255)

FRONT = ("Turn this into a real photograph. Keep the woman's face, long dark wavy hair with bangs, neck and shoulders exactly as they are, and keep the outline of her body exactly as in the reference. The painted body becomes a real, natural adult body: a visibly full, heavy, naturally rounded bust filling the top, a narrow defined waist, "
         "wide rounded hips and full thighs, with soft realistic anatomy. She stands upright and neutral, facing the camera, weight on both feet, arms relaxed and slightly away from her torso, seen from head to knees. She wears a plain solid royal blue two-piece bikini, opaque and lined: a supportive top with medium coverage and wide straps, and classic mid-rise full-coverage bottoms. "
         "Her skin has one even natural tone everywhere, matching her face and shoulders, warm light-tan, with fine real skin texture, clear skin. Soft daylight from the window on the left, plain light grey wall. Photorealistic photograph, 50mm lens, true-to-life colour.")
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
    c, K = canvas(np.asarray(Image.open(twin).convert("RGB"))); png(c, O / "canvas.png"); png(K * 255, O / "keep.png"); g = guide_front(c, K); png(g, O / "guide_front.png")
    solid = K > .98; m = binary_dilation(~solid & (Y > 480 - 0 * X), iterations=10) | (X < OX + 30) | (X > OX + 916); png(m * 255., O / "mask_front.png"); return c, K
if __name__ == "__main__":
    cmd, twin, O = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); O.mkdir(parents=True, exist_ok=True)
    if cmd == "front": assert hashlib.sha256(twin.read_bytes()).hexdigest() == TWIN, "not the Krea-only twin"
    c, K = prep(twin, O)
    if cmd == "front":
        G, C, M = O / "guide_front.png", O / "canvas.png", O / "mask_front.png"
        P2 = FRONT.replace("Turn this into a real photograph.", "Make this a sharp, real photograph with crisp natural skin and fabric detail.")
        def comp(n): r = np.asarray(Image.open(O / f"front_{n}_raw.png").convert("RGB")).astype(float); png(r * (1 - K[..., None]) + c * K[..., None], O / f"front_{n}.png")
        for n, refs, st, seed in (("E_twin97", [C], .97, 2612802), ("F_twin_guide97", [G, C], .97, 2612802), ("G_twin95", [C], .95, 2612803)): gen(O / f"front_{n}_raw.png", FRONT, refs, seed, st, G, M); comp(n)
        E = O / "front_E_twin97.png"; gen(O / "front_H_refineE_raw.png", P2, [E], 2612804, 1.0, E, M); comp("H_refineE")
        sh = Image.new("RGB", (4 * 608, 856)); [sh.paste(Image.open(p).resize((608, 856), Image.LANCZOS), (i * 608, 0)) for i, p in enumerate(sorted(q for q in O.glob("front_[E-H]_*.png") if not q.stem.endswith("raw")))]; sh.save(O / "front_variants2.jpg", quality=92); print("FRONT_DONE")
