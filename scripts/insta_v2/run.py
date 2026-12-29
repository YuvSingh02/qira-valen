#!/usr/bin/env python3
"""run.py build [IDS...] | post [IDS...] : no IDS = the 30 first attempts; IDS = one retry each (seed + 50). Mick's original Krea 2 workflow, only values changed. post proves the sent jobs, copies PNGs and builds sheets."""
import copy, hashlib, json, os, shutil, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; W = Path("/workspace/insta_v2"); O = Path("/workspace/acfs-env/ComfyUI/output"); c = json.load(open(R / "configs/insta_v2_test1.json")); ids = sys.argv[2:]; a = 2 if ids else 1
J = [dict(x, seed=x["seed"] + 50 * (a - 1), attempt=a) for x in c["images"] if not ids or x["id"] in ids]; name = lambda x: f"{x['id']}_a{x['attempt']}_s{x['seed']}"; assert len(J) == (len(ids) or 30)
if sys.argv[1] == "build":
    raw = Path("/workspace/acfs/workflows/original/260713_MICKMUMPITZ_KREA-2-IMG_1-0.json").read_bytes(); assert hashlib.sha256(raw).hexdigest() == "e36c85f2a15f5ce0a701af4db1f5cfe85f4bdad7e205609831dc5580fefbe8af"; o = json.loads(raw); (W / "wf").mkdir(parents=True, exist_ok=True); plan = []
    for x in J:
        w = copy.deepcopy(o); V = {n["id"]: n["widgets_values"] for n in w["nodes"] if n.get("widgets_values")}; V[1][0] = c["model"]; V[28][:2] = [c["lora"], x["strength"]]; V[4][0] = x["prompt"]; V[6][:2] = c["size"]; V[7][:3] = [x["seed"], "fixed", c["steps"]]; V[20][0] = f"insta_v2/{name(x)}"
        assert V[7][3:6] == [1, "er_sde", "simple"] and V[29][2] == .02; f = W / "wf" / f"{name(x)}.json"; assert not f.exists(), f; f.write_text(json.dumps(w)); plan.append(dict(file=str(f), step=1500, prompt_id=x["id"], seed=x["seed"]))
    (W / f"plan{a}.json").write_text(json.dumps(plan)); print("BUILD_OK", len(plan)); sys.exit()
r = {Path(x["file"]).stem: x for x in map(json.loads, (W / f"run{a}/results.jsonl").read_text().splitlines())}; assert len(r) == len(J); (W / "png").mkdir(exist_ok=True); man = json.loads((W / "manifest.json").read_text()) if a == 2 else []
for x in J:
    k = name(x); j = json.load(open(W / f"run{a}/sent" / f"{k}.json")); assert r[k]["status"] == "success" and j["4"]["inputs"]["text"] == x["prompt"] and j["28"]["inputs"]["lora_name"] == c["lora"] and j["28"]["inputs"]["strength_model"] == .8 and j["7"]["inputs"]["seed"] == x["seed"] and [j["6"]["inputs"][q] for q in ("width", "height")] == c["size"]
    z = r[k]["outputs"][0]; f = W / "png" / f"{k}.png"; shutil.copyfile(O / z["subfolder"] / z["filename"], f); man.append(dict(x, file=f.name, seconds=r[k]["seconds"], sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
(W / "manifest.json").write_text(json.dumps(man, indent=1))
from PIL import Image, ImageDraw, ImageFont
(W / "sheets").mkdir(exist_ok=True); F = ImageFont.load_default(20)
for p in c["posts"]:
    m = [x for x in man if x["post"] == p["n"]]
    if ids and not any(x["attempt"] == 2 for x in m): continue
    w, h = 620, 775; Z = Image.new("RGB", (len(m) * (w + 6) - 6, h + 34), "white"); d = ImageDraw.Draw(Z)
    for i, x in enumerate(sorted(m, key=lambda x: (x["shot"], x["attempt"]))): Z.paste(Image.open(W / "png" / x["file"]).convert("RGB").resize((w, h), Image.LANCZOS), (i * (w + 6), 34)); d.text((i * (w + 6) + 6, 6), f"{x['id']}  {x['kind']}  seed {x['seed']}" + ("  RETRY" if x["attempt"] == 2 else ""), fill=(200, 0, 0) if x["attempt"] == 2 else 0, font=F)
    for q in range(90, 50, -3):
        g = W / "sheets" / f"{p['slug']}.jpg"; Z.save(g, quality=q)
        if os.path.getsize(g) < 540000: break
print("POST_OK", len(man), "images,", round(sum(x["seconds"] for x in man)), "s generation")
