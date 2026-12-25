#!/usr/bin/env python3
"""V2 feasibility: ONE masked bikini body edit on a COPY of C5 with FLUX.2 klein 4B (Apache 2.0). C5 itself is only read.
Chain = run_body_edit_q05.py minus the 9B-only consistency LoRA and the noncommercial IdentityGuidance node.
C5 is an AI-generated fictional adult; its hash is checked. Ordinary opaque swimwear, neutral pose.
  klein4b_edit.py prep C5.png OUT [strength]   reference + masks, no GPU  |  klein4b_edit.py run C5.png OUT   one image on ComfyUI :8388"""
import hashlib, json, shutil, sys, time, urllib.request, uuid
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import binary_dilation, gaussian_filter, map_coordinates
SRC, O = Path(sys.argv[2]), Path(sys.argv[3]); O.mkdir(parents=True, exist_ok=True); SHA = "826ab42b137393f5ef38244c18e2fd9aededc0eabcce90f7a723d574ed2256e8"; SEED = 2612701
AMT = dict(bust=15., waist=5., hip=16.)                                     # px per side added to C5 (moderate)
assert hashlib.sha256(SRC.read_bytes()).hexdigest() == SHA, "not the approved C5"
src = np.asarray(Image.open(SRC).convert("RGB")); H, W = src.shape[:2]; Y, X = np.mgrid[0:H, 0:W].astype(float); yy = np.arange(H, dtype=float); CX = 540.
ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
ys = [0, 690, 770, 850, 930, 965, 1050, 1120, 1200, 1300, 1439]             # torso outline of C5
left = np.interp(yy, ys, [345, 343, 334, 358, 378, 368, 325, 290, 268, 260, 285]); right = np.interp(yy, ys, [752, 752, 758, 740, 716, 708, 752, 782, 800, 810, 812])
gate = ss((yy - 686) / 55); wb = np.exp(-((yy - 790) / 58) ** 2 / 1.4) * gate; ww = np.exp(-((yy - 940) / 70) ** 2 / 1.4) * gate; wh = ss((yy - 1000) / 180) * (1 - .15 * ss((yy - 1260) / 180))
dx = AMT["hip"] * wh - AMT["waist"] * ww + AMT["bust"] * wb
arms = 10. * ss((yy - 690) / 190)                                           # arms and hands: one smooth sideways shift, no bulge
def field(x):
    r = np.abs(x - CX); s = np.sign(x - CX); L = x < CX; e = np.where(L, (CX - left)[:, None], (right - CX)[:, None]); far = np.where(L, 362., 352.); dec = np.where(L, 30., 90.)
    t = ss((r - e) / (55 - 21 * ww[:, None])); out = (dx[:, None] * (1 - t) + arms[:, None] * t) * (1 - ss((r - far) / dec))             # ends before the window frame
    return s * np.where(r <= e, dx[:, None] * r / e, out)
sx = X.copy()
for _ in range(14): sx = X - field(sx)
ref = np.stack([map_coordinates(src[..., k].astype(float), [Y, sx], order=3, mode="nearest") for k in range(3)], -1); moved = np.abs(X - sx) > .02
g = lambda cx, cy, rx, ry: np.exp(-(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)); sh = sum(.05 * g(c, 765, 62, 45) - .10 * g(c, 868, 88, 24) for c in (446, 644)) - .05 * g(545, 800, 18, 60)
ref = np.where(moved[..., None] | (np.abs(sh * gate[:, None]) > .002)[..., None], np.clip(np.rint(ref * (1 + sh * gate[:, None])[..., None]), 0, 255), src).astype(np.uint8); moved |= np.abs(sh * gate[:, None]) > .002
q = ref.astype(float); luma = q @ [.299, .587, .114]
hair = 1 - ss((gaussian_filter(luma, .6) - 72) / 34); low = ss((Y - 648) / 16) * ss((X - 672) / 16); hair = hair * (1 - low) + low * (1 - ss((gaussian_filter(luma, .6) - 48) / 24)); hair[692:] = 0                             # soft hair matte; hair ends at row ~685
m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); r1 = range(690, 990, 5)                            # tank: outline + 9 px
d.polygon([(left[y] - dx[y] - 9, y) for y in r1] + [(right[y] + dx[y] + 9, y) for y in reversed(r1)], fill=255); d.polygon([(345, 700), (345, 640), (440, 600), (455, 628), (500, 650), (545, 657), (600, 650), (640, 626), (655, 600), (752, 640), (752, 700)], fill=255)
tank = np.asarray(m.filter(ImageFilter.MaxFilter(9))) > 0
skin = binary_dilation(gaussian_filter(q[..., 0] - q[..., 1], 1.5) > 9, iterations=2) & (Y > 1195) & (np.abs(X - CX) > 215)     # hands stay original
leg = (X > (left - dx)[:, None] - 7) & (X < (right + dx)[:, None] + 7) & (Y > 930) & ~skin
A = gaussian_filter((tank | leg).astype(float), 3.0); A[(Y < 590)] = 0; A *= 1 - hair; A[A < .01] = 0
lat = binary_dilation(gaussian_filter((tank | leg).astype(float), 3.0) > .05, iterations=16); lat[:575] = False
Image.fromarray(ref).save(O / "reference.png"); Image.fromarray((lat * 255).astype(np.uint8)).save(O / "mask_edit.png"); Image.fromarray((A * 255).astype(np.uint8)).save(O / "mask_paste.png")
hold = (~moved) & (A == 0); solid = (hair > .98) & (Y < 690) & (luma < 100)
if sys.argv[1] == "prep":
    ov = np.where(A[..., None] > .02, ref * (1 - .5 * A[..., None]) + np.array([255, 0, 0]) * .5 * A[..., None], ref).astype(np.uint8); S = Image.new("RGB", (3 * W, H)); [S.paste(Image.fromarray(i), (n * W, 0)) for n, i in enumerate((src, ref, ov))]; S.save(O / "preview.png"); print("PREP_OK untouched %.1f%%" % (100 * hold.mean())); sys.exit()
PROMPT = ("Keep this exact woman and this exact photograph: her face, long dark wavy hair with bangs, skin tone, standing pose, arms, hands, camera angle and framing stay exactly as in the reference. Change only her clothes: instead of the tank top and leggings "
          "she wears a plain solid royal blue two-piece bikini, an opaque lined supportive top with medium coverage and classic mid-rise bottoms with full coverage, without patterns or logos. Her midriff, waist, hips and thighs are bare natural skin in the same skin tone as her arms. "
          "Her adult body is a natural hourglass exactly following the outline in the reference: a full rounded bust, a defined waist, wide rounded hips and full thighs, with realistic anatomy. Same soft daylight from the window on the left, same plain grey wall. Photorealistic photograph, natural skin texture, true-to-life colour.")
L = lambda n: [str(n), 0]; C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"; (C / "input/qira_v2").mkdir(exist_ok=True); [shutil.copy(O / f, C / "input/qira_v2" / f) for f in ("reference.png", "mask_edit.png")]
P = {"1": ("UNETLoader", dict(unet_name="flux-2-klein-4b.safetensors", weight_dtype="default")), "3": ("LoadImage", dict(image="qira_v2/reference.png")), "4": ("VAELoader", dict(vae_name="flux2-vae.safetensors")), "5": ("VAEEncode", dict(pixels=L(3), vae=L(4))),
     "7": ("CLIPLoader", dict(clip_name="qwen_3_4b.safetensors", type="flux2", device="default")), "8": ("CLIPTextEncode", dict(text=PROMPT, clip=L(7))), "9": ("ReferenceLatent", dict(conditioning=L(8), latent=L(5))), "10": ("FluxGuidance", dict(conditioning=L(9), guidance=4)),
     "11": ("BasicGuider", dict(model=L(1), conditioning=L(10))), "12": ("KSamplerSelect", dict(sampler_name="euler")), "13": ("Flux2Scheduler", dict(steps=20, width=W, height=H)), "14": ("RandomNoise", dict(noise_seed=SEED)), "15": ("LoadImageMask", dict(image="qira_v2/mask_edit.png", channel="red")),
     "16": ("SetLatentNoiseMask", dict(samples=L(5), mask=L(15))), "17": ("SamplerCustomAdvanced", dict(noise=L(14), guider=L(11), sampler=L(12), sigmas=L(13), latent_image=L(16))), "18": ("VAEDecode", dict(samples=L(17), vae=L(4))), "22": ("SaveImage", dict(images=L(18), filename_prefix="qira_v2/klein4b_raw"))}
P = {k: dict(class_type=a, inputs=b) for k, (a, b) in P.items()}; J = lambda u, b=None: json.loads(urllib.request.urlopen(urllib.request.Request(B + u, json.dumps(b).encode() if b else None, {"Content-Type": "application/json"}), timeout=60).read())
assert not (O / "job.json").exists(), "already run once"; (O / "job.json").write_text(json.dumps(P, indent=1)); t = time.time(); pid = J("/prompt", dict(prompt=P, client_id=str(uuid.uuid4())))["prompt_id"]
while True:
    h = J(f"/history/{pid}")
    if pid in h and h[pid].get("status", {}).get("completed") is not None: break
    time.sleep(1)
assert h[pid]["status"]["status_str"] == "success", str(h[pid]["status"])[:1500]; sec = time.time() - t; o = h[pid]["outputs"]["22"]["images"][0]; shutil.copy(C / "output" / o["subfolder"] / o["filename"], O / "raw.png")
a = A[..., None]; fin = np.where(a > 0, np.rint(np.asarray(Image.open(O / "raw.png").convert("RGB")) * a + ref * (1 - a)), ref).astype(np.uint8); Image.fromarray(fin).save(O / "C5_copy_bikini_klein4b.png"); back = np.asarray(Image.open(O / "C5_copy_bikini_klein4b.png")).astype(int); D = np.abs(back - src).max(-1)
rep = dict(seconds=round(sec, 1), seed=SEED, added_px_per_side=AMT, source_sha256=SHA, result_sha256=hashlib.sha256((O / "C5_copy_bikini_klein4b.png").read_bytes()).hexdigest(), rows_0_589_max_diff=int(D[:590].max()), hair_pixels=int(solid.sum()), hair_max_diff=int(D[solid].max()), untouched_pct=round(100 * hold.mean(), 1), untouched_max_diff=int(D[hold].max()), prompt=PROMPT); (O / "report.json").write_text(json.dumps(rep, indent=1))
F = ImageFont.load_default(size=34); S = Image.new("RGB", (2 * W + 12, H + 56), (12, 12, 12)); d = ImageDraw.Draw(S)
for n, (l, i) in enumerate((("ORIGINAL C5", src), ("TEST COPY, Klein 4B", fin))): d.text((n * (W + 12) + 10, 8), l, fill=(255, 210, 0), font=F); S.paste(Image.fromarray(i), (n * (W + 12), 56))
S.save(O / "side_by_side.jpg", quality=94); assert hashlib.sha256(SRC.read_bytes()).hexdigest() == SHA; print("KLEIN4B_EDIT_DONE", {k: v for k, v in rep.items() if k != "prompt"})
