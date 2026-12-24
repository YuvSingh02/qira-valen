#!/usr/bin/env python3
"""Validate the exact jobs the editor sent, crop faces (AutoCropFaces, as in the F05 project), build numbered sheets."""
import argparse, hashlib, json, shutil, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument("--source", default="/workspace/acfs"); ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI")
ap.add_argument("--config", default="configs/candidates_round1.json"); ap.add_argument("--ev", required=True); ap.add_argument("--out", required=True); ap.add_argument("--compare", help="folder of an earlier result: adds its --compare-id tile first"); ap.add_argument("--compare-id", default="Q05"); a = ap.parse_args()
sys.path.insert(0, a.source + "/scripts/generation"); import run_ccc_pilot as P
base = "http://127.0.0.1:8388"; info = P.get(base + "/object_info"); C, E, O = Path(a.comfy), Path(a.ev), Path(a.out)
cfg = json.load(open(a.config)); rec = {}; tag = cfg.get("tag", "round1")
text = lambda c: c.get("prompt") or cfg["shared_template"].format(face=c["face"], hair=c["hair"])
for l in (E / "results.jsonl").read_text().splitlines(): r = json.loads(l); rec[r["prompt_id"]] = r
for d in ("images", "faces", "sheets"): (O / d).mkdir(parents=True, exist_ok=True)
(C / "input/qira").mkdir(parents=True, exist_ok=True); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
items, bad = [], []
for c in cfg["candidates"]:
    r = rec[c["id"]]; s = json.load(open(E / "sent" / f"{c['id']}.json")); k = s["7"]["inputs"]; pr = []
    if any("Lora" in v["class_type"] for v in s.values()): pr.append("a LoRA was sent")
    if k["model"] != ["1", 0]: pr.append("KSampler not fed by the bare UNET")
    if (k["seed"], k["steps"], k["cfg"], k["sampler_name"], k["scheduler"], k["denoise"]) != (c["seed"], 10, 1, "er_sde", "simple", 1): pr.append("sampler")
    if s["1"]["inputs"]["unet_name"] != "krea2_turbo_fp8_scaled.safetensors": pr.append("unet")
    if s["4"]["inputs"]["text"] != text(c): pr.append("prompt")
    if r["status"] != "success" or len(r["outputs"]) != 1: pr.append("status")
    o = r["outputs"][0]; img = O / "images" / f"{c['id']}_s{c['seed']}.png"; shutil.copy(C / "output" / o["subfolder"] / o["filename"], img)
    if Image.open(img).size != (1088, 1440): pr.append("size")
    shutil.copy(img, C / "input/qira" / img.name)
    d = P.defaults(info, "AutoCropFaces"); d.update(image=["1", 0], number_of_faces=1)
    h = P.run(base, {"1": {"class_type": "LoadImage", "inputs": {"image": f"qira/{img.name}"}}, "2": {"class_type": "AutoCropFaces", "inputs": d},
                     "3": {"class_type": "SaveImage", "inputs": {"images": ["2", 0], "filename_prefix": f"qira/{tag}_faces/{c['id']}"}}})
    fs = [C / "output" / m["subfolder"] / m["filename"] for x in h.get("outputs", {}).values() for m in x.get("images", [])]
    face = O / "faces" / f"{c['id']}_face.png"
    if fs: shutil.copy(fs[0], face)
    else: pr.append("no face")
    items.append({"id": c["id"], "seed": c["seed"], "seconds": r["seconds"], "sha256": sha(img), "face_sha256": sha(face) if fs else None, "problems": pr}); bad += pr
try: F = ImageFont.load_default(size=30)
except TypeError: F = ImageFont.load_default()
cmp = []
if a.compare:
    old = next(i for i in json.load(open(Path(a.compare) / "manifest.json"))["items"] if i["id"] == a.compare_id)
    assert sha(next((Path(a.compare) / "images").glob(a.compare_id + "_*"))) == old["sha256"]; cmp = [{**old, "old": True}]
def sheet(src, tw, th, cols, name):
    L = 44; T = cmp + items; rows = -(-len(T) // cols); S = Image.new("RGB", (cols * tw, rows * (th + L)), (20, 20, 20)); d = ImageDraw.Draw(S)
    for i, it in enumerate(T):
        x, y = i % cols * tw, i // cols * (th + L); d.text((x + 10, y + 5), f"{it['id']}{'  ORIGINAL' if it.get('old') else ''}  seed {it['seed']}", fill=(255, 210, 0), font=F)
        p = next(((Path(a.compare) if it.get("old") else O) / src).glob(it["id"] + "_*"), None)
        if p: m = Image.open(p).convert("RGB"); m = m.resize((round(m.width * min(tw / m.width, th / m.height)), round(m.height * min(tw / m.width, th / m.height))), Image.LANCZOS); S.paste(m, (x + (tw - m.width) // 2, y + L))
    S.save(O / "sheets" / name, quality=90)
sheet("images", 480, 635, 5 if cmp else 4, "candidates_full.jpg"); sheet("faces", 480, 480, 5 if cmp else 4, "candidates_faces.jpg")
json.dump({"settings": cfg["settings"], "items": items}, open(O / "manifest.json", "w"), indent=1)
print("POST_FAIL" if bad else "POST_OK", len(items), bad)
