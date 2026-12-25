#!/usr/bin/env python3
"""Instagram collection V1.   insta.py build ACFS OUT | post N   (one image = one attempt; nothing is ever regenerated)
F05's unchanged text-only builder makes each graph; only LoRA file, strength (0.80 / 0.96) and output name are patched, and the diff is asserted."""
import copy, hashlib, json, shutil, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "scripts/phase9d")); from prep import LORA, diff
c = json.load(open(R / "configs/insta_v1.json")); W = Path("/workspace/insta_v1"); EL = "krea/style/krea-smartphone-photo-slider.safetensors"
name = lambda x: f"{x['id']}_c1500_s{x['seed']}"
if sys.argv[1] == "build":
    A, O = Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(); (O / "wf").mkdir(parents=True, exist_ok=True)
    t = json.load(open(A / "configs/phase9d_text_prompts.json")); b = t["images"][0]; assert b["steps"] == 8 and b["extra_lora"] == {"name": EL, "strength": 0.6}
    t["images"] = [dict(b, id=x["id"], prompt=x["prompt"], seed=x["seed"], width=1024, height=1280) for x in c["images"]]; f = O / "cfg.json"; f.write_text(json.dumps(t))
    subprocess.run([sys.executable, str(A / "scripts/eval/make_krea_7a_workflows.py"), "--repo", str(A), "--out", str(O / "f05"), "--config", str(f), "--tag", "phase9d"], check=True, stdout=subprocess.DEVNULL); plans = {}
    for x, q in zip(c["images"], json.load(open(O / "f05/plan.json"))):
        o = json.loads(Path(q["file"]).read_text()); w = copy.deepcopy(o); V = lambda i: next(n for n in w["nodes"] if n["id"] == i)["widgets_values"]; assert V(7)[:3] == [x["seed"], "fixed", 8] and V(4)[0] == x["prompt"] and V(6)[:2] == [1024, 1280]
        V(28)[:2] = [LORA.format(1500), x["strength"]]; V(20)[0] = f"insta_v1/{x['slug']}/{name(x)}"; assert len(diff(o, w)) == 2 + (x["strength"] != 0.96) and sum("Lora" in n["type"] for n in w["nodes"]) == 2
        g = O / "wf" / x["slug"] / f"{name(x)}.json"; g.parent.mkdir(exist_ok=True); g.write_text(json.dumps(w)); plans.setdefault(x["post"], []).append(dict(file=str(g), step=1500, prompt_id=x["id"], seed=x["seed"]))
    for n, p in plans.items(): (O / f"plan_{n:02d}.json").write_text(json.dumps(p))
    print("INSTA_WORKFLOWS_OK", sum(map(len, plans.values())), len(plans)); sys.exit()
N = int(sys.argv[2]); P0 = c["posts"][N - 1]; X = [x for x in c["images"] if x["post"] == N]
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
from PIL import Image, ImageDraw, ImageFont
C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"; info = P.get(B + "/object_info"); E = W / f"run_{N:02d}"; O = W / "instagram_collection_v1" / P0["slug"]; [(O / d).mkdir(parents=True, exist_ok=True) for d in ("png", "jpg", "workflows", "faces")]; (C / "input/insta").mkdir(exist_ok=True)
rows = {r["prompt_id"]: r for r in map(json.loads, (E / "results.jsonl").read_text().splitlines())}; assert len(rows) == len(X); base, man = None, []
for x in X:
    k = name(x); r = rows[x["id"]]; j = json.load(open(E / "sent" / f"{k}.json")); L = {n: v["inputs"] for n, v in j.items() if "Lora" in v["class_type"]}; s = j["7"]["inputs"]
    assert r["status"] == "success" and L["28"]["lora_name"] == LORA.format(1500) and L["28"]["strength_model"] == x["strength"] and len(L) == 2 and [(v["lora_name"], v["strength_model"]) for n, v in L.items() if n != "28"] == [(EL, 0.6)]
    assert (s["seed"], s["steps"], s["cfg"], s["sampler_name"], s["scheduler"], s["denoise"]) == (x["seed"], 8, 1, "er_sde", "simple", 1) and j["4"]["inputs"]["text"] == x["prompt"] and (j["6"]["inputs"]["width"], j["6"]["inputs"]["height"]) == (1024, 1280)
    j["28"]["inputs"].pop("strength_model"); j["20"]["inputs"].pop("filename_prefix"); j["4"]["inputs"].pop("text"); s.pop("seed"); [v.pop("_meta", 0) for v in j.values()]; base = base or j; assert base == j, k
    o = r["outputs"][0]; f = O / "png" / f"{k}.png"; shutil.copyfile(C / "output" / o["subfolder"] / o["filename"], f); im = Image.open(f).convert("RGB"); assert im.size == (1024, 1280)
    im.save(O / "jpg" / f"{x['id']}.jpg", quality=96, subsampling=0); shutil.copyfile(W / "wf" / x["slug"] / f"{k}.json", O / "workflows" / f"{k}.json"); x["face"] = None
    if x["character"]:
        shutil.copyfile(f, C / f"input/insta/{k}.png")
        try: h = P.run(B, P.crop_prompt(info, f"insta/{k}.png", f"insta_faces/{k}")); m = [i for v in h["outputs"].values() for i in v.get("images", [])][0]; x["face"] = O / "faces" / f"{x['id']}.png"; shutil.copyfile(C / "output" / m["subfolder"] / m["filename"], x["face"])
        except Exception: print("no face crop", x["id"])
    man.append(dict(id=x["id"], seed=x["seed"], character_strength=x["strength"], elusarca=0.6, seconds=r["seconds"], sha256=hashlib.sha256(f.read_bytes()).hexdigest(), png=f"png/{k}.png", jpg=f"jpg/{x['id']}.jpg", prompt=x["prompt"]))
F = ImageFont.load_default(size=24)
def sheet(cells, w, h, out, cols=4):
    n = -(-len(cells) // cols); S = Image.new("RGB", (cols * (w + 8), n * (h + 44)), (12, 12, 12)); d = ImageDraw.Draw(S)
    for i, (l, p) in enumerate(cells):
        a, b = i % cols * (w + 8), i // cols * (h + 44); d.text((a + 8, b + 7), l, fill=(255, 210, 0), font=F)
        if p: z = Image.open(p).convert("RGB"); q = min(w / z.width, h / z.height); z = z.resize((round(z.width * q), round(z.height * q)), Image.LANCZOS); S.paste(z, (a, b + 38))
    S.save(out, quality=90)
sheet([(f"{x['shot']:02d}   strength {x['strength']:.2f}", O / "png" / f"{name(x)}.png") for x in X], 640, 800, O / f"contact_{P0['slug']}.jpg")
sheet([("C5 master", "/workspace/p9dq/result/faces/MASTER.png")] + [(f"{x['shot']:02d}", x["face"]) for x in X if x["character"]], 440, 440, O / f"faces_vs_C5_{P0['slug']}.jpg")
(O / "manifest.json").write_text(json.dumps(dict(P0, images=man), indent=1, ensure_ascii=False)); print(f"INSTA_PROOF_OK post {N}: {len(X)} images, {sum(m['seconds'] for m in man):.0f} s")
