#!/usr/bin/env python3
"""Proof, face crops and private sheets for the 39 images. Every job the editor sent is compared with the job F05 really sent in Phase 9D:
only LoRA file, LoRA strength, prompt and output name may differ. Sheets contain the private references: never commit them.  post.py proof|sheets"""
import copy, hashlib, itertools, json, shutil, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat
W0 = Path("/workspace/p9dq"); I = W0 / "inputs"; O = W0 / "result"; C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"; ST = [1000, 1250, 1500]
cfg = json.load(open(Path(__file__).resolve().parents[2] / "configs/phase9d_recreation_prompts.json")); IT = {i["ref"]: i for i in cfg["images"]}; plan = json.load(open(W0 / "wf/plan.json")); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for d in ("images", "faces", "sheets_private/compare", "sheets_private/faces", "review"): (O / d).mkdir(parents=True, exist_ok=True)
if sys.argv[1] == "proof":
    sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
    info = P.get(B + "/object_info"); rows = [json.loads(l) for l in (W0 / "run/results.jsonl").read_text().splitlines()]; assert len(rows) == 39, len(rows); R = {r["prompt_id"]: r for r in rows}; meta, bad = [], []
    def face(src, key):
        t = C / "input/p9dq"; t.mkdir(parents=True, exist_ok=True); Image.open(src).convert("RGB").save(t / f"{key}.png")
        try: h = P.run(B, P.crop_prompt(info, f"p9dq/{key}.png", f"p9dq_faces/{key}")); m = [i for v in h["outputs"].values() for i in v.get("images", [])][0]; shutil.copyfile(C / "output" / m["subfolder"] / m["filename"], O / "faces" / f"{key}.png"); return True
        except Exception as e: print("no face crop", key, type(e).__name__); return False
    for p in plan:
        r, it, pr = R[p["prompt_id"]], IT[p["ref"]], []; s = json.load(open(W0 / "run/sent" / f"{p['key']}.json")); f = json.load(open(I / "proven_sent" / f"{p['f05']}.json")); a, b = copy.deepcopy(s), copy.deepcopy(f)
        if (s["28"]["inputs"]["lora_name"], s["28"]["inputs"]["strength_model"]) != (cfg["character_lora"].format(p["step"]), 0.8): pr.append("character LoRA")
        if s["4"]["inputs"]["text"] != it["prompt"] or (it["mode"] == "pose" and s["103"]["inputs"]["prompt"] != it["prompt"]): pr.append("prompt")
        for q in (a, b):
            for n in q.values(): n.pop("_meta", 0)
            for n, k in (("28", "lora_name"), ("28", "strength_model"), ("4", "text"), ("103", "prompt"), ("20", "filename_prefix")): q.get(n, {}).get("inputs", {}).pop(k, None)
        if a != b: pr.append("job differs from the proven F05 job: " + str([n for n in set(a) | set(b) if a.get(n) != b.get(n)]))
        if r["status"] != "success" or len(r["outputs"]) != 1: pr.append("status")
        x = r["outputs"][0]; dst = O / "images" / f"{p['key']}.png"; shutil.copyfile(C / "output" / x["subfolder"] / x["filename"], dst); im = Image.open(dst)
        if im.size != (it["width"], it["height"]) or max(ImageStat.Stat(im.convert("L")).stddev) < 3: pr.append("size or blank")
        meta.append(dict(key=p["key"], ref=p["ref"], checkpoint=p["step"], seed=it["seed"], mode=it["mode"], size=im.size, sha256=sha(dst), seconds=r["seconds"], face_crop=face(dst, p["key"]), problems=pr)); bad += pr
    for n in IT:                                                                                   # the checkpoint really changes the picture
        for u, v in itertools.combinations(ST, 2):
            z = [Image.open(O / "images" / f"P9DQ_{n}_c{k}_s{IT[n]['seed']}.png").convert("RGB") for k in (u, v)]
            if sum(ImageStat.Stat(ImageChops.difference(*z)).mean) / 3 < 0.5: bad.append(f"{n}: {u} and {v} nearly identical")
    face(I / "master_QIRA_C5_final.png", "MASTER"); [face(f, f.stem) for f in sorted((I / "references").glob("ref*"))]
    json.dump(dict(images=meta, problems=bad), open(O / "manifest.json", "w"), indent=1); (O / "images.sha256").write_text("".join(f"{m['sha256']}  {m['key']}.png\n" for m in meta))
    print("P9DQ_PROOF_OK" if not bad else f"P9DQ_PROOF_BAD {bad}", len(meta), "| no face crop:", [m["key"] for m in meta if not m["face_crop"]]); sys.exit(bool(bad))
F = lambda n: ImageFont.load_default(size=n); Y = (255, 210, 0)
def tile(p, w, h):
    t = Image.new("RGB", (w, h), (28, 28, 28))
    if p and Path(p).exists(): i = Image.open(p).convert("RGB"); z = min(w / i.width, h / i.height); i = i.resize((round(i.width * z), round(i.height * z)), Image.LANCZOS); t.paste(i, ((w - i.width) // 2, (h - i.height) // 2))
    else: ImageDraw.Draw(t).text((12, h // 2), "no face found", fill=(255, 90, 90), font=F(24))
    return t
def sheet(cells, cols, w, h, out, title=None):
    top = 44 if title else 0; rows = -(-len(cells) // cols); S = Image.new("RGB", (cols * (w + 8), top + rows * (h + 34)), (12, 12, 12)); d = ImageDraw.Draw(S)
    if title: d.text((8, 8), title, fill="white", font=F(26))
    for k, (lab, p) in enumerate(cells): x, y = k % cols * (w + 8), top + k // cols * (h + 34); d.text((x + 6, y + 5), lab, fill=Y, font=F(20)); S.paste(tile(p, w, h), (x, y + 32))
    S.save(out, quality=93)
M = I / "master_QIRA_C5_final.png"; fc = lambda k: O / "faces" / f"{k}.png"
for n, it in sorted(IT.items()):
    ref = next((I / "references").glob(f"ref{n}.*")); k = lambda s: f"P9DQ_{n}_c{s}_s{it['seed']}"; im = [(f"checkpoint {s}", O / "images" / f"{k(s)}.png") for s in ST]; fs = [(f"checkpoint {s}", fc(k(s))) for s in ST]; t = f"Reference {n}   seed {it['seed']}   {'pose 0.40' if it['mode'] == 'pose' else 'text only'}   LoRA 0.80 + Elusarca 0.60"
    sheet([("Original reference (private)", ref), ("Qira C5 master", M)] + im, 5, 600, 800, O / f"sheets_private/compare/{n}.jpg", t); sheet([("Original reference (private)", fc(ref.stem)), ("Qira C5 master", fc("MASTER"))] + fs, 5, 600, 600, O / f"sheets_private/faces/{n}.jpg", t + "   FACES")
    sheet([("ref " + n, ref)] + im, 2, 396, 396, O / f"review/i{n}.png"); sheet([("C5", fc("MASTER"))] + fs, 2, 396, 396, O / f"review/f{n}.png")
sheet([(f"{n} / {s}", O / "images" / f"P9DQ_{n}_c{s}_s{IT[n]['seed']}.png") for s in ST for n in sorted(IT)], 13, 300, 400, O / "sheets_private/contact.jpg", "Rows: checkpoint 1000, 1250, 1500"); print("P9DQ_SHEETS_OK", len(IT))
