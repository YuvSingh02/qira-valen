#!/usr/bin/env python3
"""Proof + numbered comparison sheets (one per prompt and seed): 4 checkpoints, each full image + face crop + C5 face. Also a memorisation check against the 36 training images."""
import json, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
E = Path(sys.argv[1]); C = Path("/workspace/acfs-env/ComfyUI"); D = Path("/workspace/qira-run/dataset"); B = "http://127.0.0.1:8388"; info = P.get(B + "/object_info"); cfg = json.load(open("configs/eval_prompts_v1.json"))
R = {(r["step"], r["prompt_id"], r["seed"]): r for r in map(json.loads, (E / "run/results.jsonl").read_text().splitlines())}; steps, seeds, pids = cfg["checkpoints"], cfg["seeds"], list(cfg["prompts"]); assert len(R) == len(steps) * len(seeds) * len(pids)
assert all(r["status"] == "success" and r["lora_sent"] == f"qira/Q1r4V4l3n_krea2_v1_{k[0]:09d}.safetensors" and r["seed_sent"] == k[2] for k, r in R.items()); print("PROOF: every image used the right checkpoint and seed,", len(R))
for d in ("images", "faces", "sheets"): (E / d).mkdir(exist_ok=True)
(C / "input/qira").mkdir(exist_ok=True); dh = lambda im: (lambda z: (z[:, 1:] > z[:, :-1]).ravel())(np.asarray(im.convert("L").resize((9, 8), 3)).astype(int)); T = {p.stem: dh(Image.open(p)) for p in (D / "final_v2/images").glob("*.png")}; near = []
for (st, pid, sd), r in R.items():
    o = r["outputs"][0]; k = f"{st}_{pid}_s{sd}"; f = E / "images" / f"{k}.png"; shutil.copyfile(C / "output" / o["subfolder"] / o["filename"], f); shutil.copyfile(f, C / f"input/qira/ev_{k}.png"); im = Image.open(f)
    c = (im.width - im.height) // 2; h = dh(im.crop((c, 0, c + im.height, im.height))); near.append((min((int((h != t).sum()), n) for n, t in T.items()), k))
    try: g = P.run(B, P.crop_prompt(info, f"qira/ev_{k}.png", f"qira/ev_faces/{k}")); m = [i for v in g["outputs"].values() for i in v.get("images", [])][0]; shutil.copyfile(C / "output" / m["subfolder"] / m["filename"], E / "faces" / f"{k}.png")
    except Exception: print("no face crop", k)
mf = json.load(open(D / "batch1/images/manifest.json"))["face_crops"]["ORIGINAL"]; F = ImageFont.load_default(size=26); n = 0
def fit(p, w, h):
    t = Image.new("RGB", (w, h), (35, 35, 35))
    if Path(p).exists(): i = Image.open(p).convert("RGB"); s = min(w / i.width, h / i.height); i = i.resize((round(i.width * s), round(i.height * s)), Image.LANCZOS); t.paste(i, ((w - i.width) // 2, (h - i.height) // 2))
    return t
for pid in pids:
    for sd in seeds:
        n += 1; X = Image.new("RGB", (1720, 1720), (15, 15, 15)); d = ImageDraw.Draw(X)
        for i, st in enumerate(steps):
            x, y, k = (i % 2) * 860, (i // 2) * 860, f"{st}_{pid}_s{sd}"; d.text((x + 8, y + 2), f"#{n:02d}  step {st}   {pid[3:]}   seed {sd}", fill=(255, 210, 0), font=F); X.paste(fit(E / "images" / f"{k}.png", 850, 478), (x + 4, y + 34)); X.paste(fit(E / "faces" / f"{k}.png", 336, 336), (x + 90, y + 516)); X.paste(fit(mf, 336, 336), (x + 440, y + 516)); d.text((x + 446, y + 520), "C5", fill=(90, 220, 110), font=F)
        X.save(E / "sheets" / f"{n:02d}_{pid[3:]}_s{sd}.jpg", quality=92)
(E / "review").mkdir(exist_ok=True); f2 = ImageFont.load_default(size=15)     # small pages for on-screen QC: per prompt, 8 faces + C5, then 8 full images
for q, pid in enumerate(pids, 1):
    X = Image.new("RGB", (858, 858)); Y = Image.new("RGB", (858, 984)); d, e = ImageDraw.Draw(X), ImageDraw.Draw(Y); X.paste(fit(mf, 284, 284), (572, 572)); d.text((576, 574), "C5 master", fill=(90, 220, 110), font=f2)
    for i, (sd, st) in enumerate((a, b) for a in seeds for b in steps):
        k = f"{st}_{pid}_s{sd}"; x, y = i % 3 * 286, i // 3 * 286; X.paste(fit(E / "faces" / f"{k}.png", 284, 284), (x, y)); d.text((x + 4, y + 2), f"{st} s{sd}", fill=(255, 210, 0), font=f2)
        x, y = seeds.index(sd) * 430, steps.index(st) * 246; Y.paste(fit(E / "images" / f"{k}.png", 428, 241), (x, y)); e.text((x + 4, y + 2), f"{st} s{sd}", fill=(255, 210, 0), font=f2)
    X.save(E / "review" / f"f{q:02d}.png"); Y.save(E / "review" / f"i{q:02d}.png")
near.sort(); json.dump({"closest_training_image_of_64": [(a, b, k) for (a, b), k in near]}, open(E / "memorisation.json", "w"), indent=1); print("closest to a training image (of 64):", [(k, b, a) for (a, b), k in near[:5]]); print("SHEETS_OK", n)
