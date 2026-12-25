#!/usr/bin/env python3
"""Proof, face crops and before/after sheets for revision 2. Sheets contain private references: never commit them."""
import copy, hashlib, json, shutil, sys
from pathlib import Path
from PIL import Image
sys.argv = ["post.py", "none"]; W1 = Path("/workspace/p9dq"); W = Path("/workspace/p9dq2"); O = W / "result"; C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
from PIL import ImageDraw, ImageFont
cfg = json.load(open(Path(__file__).resolve().parents[2] / "configs/phase9d_v2_prompts.json")); IT = {i["ref"]: i for i in cfg["images"] if i["approved"]}; plan = json.load(open(W / "wf/plan.json")); info = P.get(B + "/object_info")
for d in ("images", "faces", "sheets_private", "review"): (O / d).mkdir(parents=True, exist_ok=True)
rows = [json.loads(l) for l in (W / "run/results.jsonl").read_text().splitlines()]; assert len(rows) == 5; R = {r["prompt_id"]: r for r in rows}; meta, bad = [], []; F = lambda n: ImageFont.load_default(size=n)
def tile(p, w, h):
    t = Image.new("RGB", (w, h), (28, 28, 28))
    if p and Path(p).exists(): i = Image.open(p).convert("RGB"); z = min(w / i.width, h / i.height); i = i.resize((round(i.width * z), round(i.height * z)), Image.LANCZOS); t.paste(i, ((w - i.width) // 2, (h - i.height) // 2))
    return t
def sheet(cells, w, h, out, title, cols=4):
    n = -(-len(cells) // cols); S = Image.new("RGB", (cols * (w + 8), 44 + n * (h + 34)), (12, 12, 12)); d = ImageDraw.Draw(S); d.text((8, 8), title, fill="white", font=F(24))
    for k, (l, p) in enumerate(cells): x, y = k % cols * (w + 8), 44 + k // cols * (h + 34); d.text((x + 6, y + 5), l, fill=(255, 210, 0), font=F(20)); S.paste(tile(p, w, h), (x, y + 32))
    S.save(out, quality=94)
for p in plan:
    n, it, r, pr = p["ref"], IT[p["ref"]], R[p["ref"]], []; s = json.load(open(W / "run/sent" / f"{p['key']}.json")); f = json.load(open(W1 / "inputs/proven_sent" / ("9d_P9D_01.json" if it["mode"] == "text" else f"{p['f05']}.json"))); a, b = copy.deepcopy(s), copy.deepcopy(f)
    if (s["28"]["inputs"]["lora_name"], s["28"]["inputs"]["strength_model"]) != ("qira/Q1r4V4l3n_krea2_v1_000001500.safetensors", 0.8): pr.append("LoRA")
    if s["4"]["inputs"]["text"] != it["prompt"] or (it["mode"] == "pose" and s["103"]["inputs"]["prompt"] != it["prompt"]): pr.append("prompt")
    if s["7"]["inputs"]["seed"] != it["seed"] or (s["6"]["inputs"]["width"], s["6"]["inputs"]["height"]) != (it["width"], it["height"]): pr.append("seed or size")
    free = [("28", "lora_name"), ("28", "strength_model"), ("4", "text"), ("103", "prompt"), ("20", "filename_prefix")] + ([("7", "seed"), ("6", "width"), ("6", "height")] if it["mode"] == "text" else [])   # 04 and 12 have no text-only F05 job: compared with F05's text job 01
    for q in (a, b):
        for x in q.values(): x.pop("_meta", 0)
        for x, k in free: q.get(x, {}).get("inputs", {}).pop(k, None)
    if a != b: pr.append("job differs from F05")
    if r["status"] != "success": pr.append("status")
    x = r["outputs"][0]; dst = O / "images" / f"{p['key']}.png"; shutil.copyfile(C / "output" / x["subfolder"] / x["filename"], dst); face = O / "faces" / f"{p['key']}.png"; (C / "input/p9dq").mkdir(exist_ok=True); shutil.copyfile(dst, C / f"input/p9dq/{p['key']}.png")
    try: h = P.run(B, P.crop_prompt(info, f"p9dq/{p['key']}.png", f"p9dq_faces/{p['key']}")); m = [i for v in h["outputs"].values() for i in v.get("images", [])][0]; shutil.copyfile(C / "output" / m["subfolder"] / m["filename"], face)
    except Exception: print("no face crop", n)
    meta.append(dict(key=p["key"], sha256=hashlib.sha256(dst.read_bytes()).hexdigest(), seconds=r["seconds"], mode=it["mode"], problems=pr)); bad += pr
    ok = f"P9DQ_{n}_c1500_s{it['seed']}.png"; ref = next((W1 / "inputs/references").glob(f"ref{n}.*")); G = W1 / "result/faces"; M = W1 / "inputs/master_QIRA_C5_final.png"
    full = [("Original reference (private)", ref), ("Qira C5 master", M), ("BEFORE: checkpoint 1500", W1 / "result/images" / ok), ("AFTER: new result", dst)]; fc = [("Original reference (private)", G / f"{ref.stem}.png"), ("Qira C5 master", G / "MASTER.png"), ("BEFORE: checkpoint 1500", G / ok), ("AFTER: new result", face)]; t = f"Reference {n}   seed {it['seed']}   {'pose 0.40' if it['mode'] == 'pose' else 'text only'}"
    sheet(full, 720, 960, O / f"sheets_private/Qira_ref{n}_before_after.jpg", t); sheet(fc, 720, 720, O / f"sheets_private/Qira_ref{n}_faces_before_after.jpg", t + "   FACES"); sheet([full[0], full[2], full[3], fc[3]], 396, 380, O / f"review/{n}.png", t, 2)
json.dump(dict(images=meta, problems=bad), open(O / "manifest.json", "w"), indent=1); (O / "images.sha256").write_text("".join(f"{m['sha256']}  {m['key']}.png\n" for m in meta)); print("P9DQ2_PROOF_OK" if not bad else f"P9DQ2_PROOF_BAD {bad}", len(meta)); sys.exit(bool(bad))
