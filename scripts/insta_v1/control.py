#!/usr/bin/env python3
"""Control for the flexibility test: Qira LoRA bypassed (node 28), everything else unchanged, same seeds.
A = existing prompt minus the trigger | B = simplified prompt (40-60 words).   control.py config | build ACFS OUT | post"""
import copy, hashlib, json, re, shutil, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "scripts/phase9d")); from prep import diff
CFG = R / "configs/flex_control.json"; W = Path("/workspace/flex_control"); EL = "krea/style/krea-smartphone-photo-slider.safetensors"; OLD = json.load(open(R / "configs/flex_test.json"))["scenarios"]
SHORT = {
 "01_beach_wink": "Phone selfie of a 25-year-old woman winking, one eye squeezed fully shut and the other wide open, with a playful lopsided smile. Her dark brown hair is soaking wet and slicked straight back off her forehead. Royal blue bikini, arm raised above eye level, ocean behind her, bright afternoon sun. Casual vacation snapshot.",
 "02_soho_smirk": "Candid phone photo of a 25-year-old woman looking back over her shoulder with a smirk, one corner of her mouth lifted and one eyebrow raised high. Her dark brown hair is perfectly straight and sleek, no waves, no bangs. Fitted white crop top, low-rise blue jeans, walking through SoHo, New York, off-centre framing.",
 "03_restaurant_surprise": "Direct-flash phone photo of a 25-year-old woman looking genuinely shocked, eyebrows raised high, eyes wide open, mouth dropped open. Her dark brown hair is up in an elegant messy bun with a few loose strands. Burgundy evening dress, seated at a warmly lit restaurant table, reacting to a friend across from her.",
 "04_morning_shy": "Candid phone photo of a 25-year-old woman smiling shyly with her lips closed, head bowed, eyes looking down at her lap. Her dark brown hair is tied in a loose messy bun, and she brushes a loose strand from her face. Oversized white T-shirt, shorts, sitting beside a bedroom window, soft morning light.",
 "05_pilates_talk": "Candid phone photo of a 25-year-old woman caught mid-sentence, lips parted as she speaks, eyebrows raised expressively, one hand gesturing, eyes on a friend beside the camera. Her dark brown hair is in a high ponytail. Fitted charcoal athletic top and matching leggings, Pilates studio with reformers, natural daylight.",
 "06_club_eyeroll": "Direct-flash phone photo of a 25-year-old woman rolling her eyes, both eyes turned up to the ceiling, lips pressed together in a sarcastic, amused look. Her dark brown hair is sleek, straight and tucked behind both ears. Black satin mini dress, leaning against a nightclub booth, coloured lights, busy crowd behind."}
def strip(p): q = re.sub(r"(^|(?<=[.] ))Q1r4V4l3n, a ", "A ", p); q = q.replace("Q1r4V4l3n, ", ""); assert "Q1r" not in q and len(p) - len(q) in (11, 11 + 0); return q
if sys.argv[1] == "config":
    im = [dict(id=x["id"], arm=a, seed=x["seed"], prompt=p, words=len(p.split())) for x in OLD for a, p in (("A_same_prompt", strip(x["prompt"])), ("B_short_prompt", SHORT[x["id"]]))]; assert len(im) == 12 and all(40 <= i["words"] <= 60 for i in im if i["arm"][0] == "B"), [i["words"] for i in im]
    CFG.write_text(json.dumps(dict(character_lora=None, elusarca=0.6, steps=8, cfg=1, sampler="er_sde", scheduler="simple", grain=0.02, width=1024, height=1280, budget=12, images=im), indent=1)); print("CONFIG_OK", [i["words"] for i in im]); sys.exit()
c = json.load(open(CFG))["images"]; name = lambda x: f"CTRL_{x['id']}_{x['arm']}_s{x['seed']}"
if sys.argv[1] == "build":
    A, O = Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(); (O / "wf").mkdir(parents=True, exist_ok=True); t = json.load(open(A / "configs/phase9d_text_prompts.json")); b = t["images"][0]; assert b["steps"] == 8 and b["extra_lora"] == {"name": EL, "strength": 0.6}
    t["images"] = [dict(b, id=f"{x['id']}_{x['arm']}", prompt=x["prompt"], seed=x["seed"], width=1024, height=1280) for x in c]; f = O / "cfg.json"; f.write_text(json.dumps(t)); plan = []
    subprocess.run([sys.executable, str(A / "scripts/eval/make_krea_7a_workflows.py"), "--repo", str(A), "--out", str(O / "f05"), "--config", str(f), "--tag", "phase9d"], check=True, stdout=subprocess.DEVNULL)
    for x, q in zip(c, json.load(open(O / "f05/plan.json"))):
        o = json.loads(Path(q["file"]).read_text()); w = copy.deepcopy(o); n = {i["id"]: i for i in w["nodes"]}; assert n[4]["widgets_values"][0] == x["prompt"] and n[7]["widgets_values"][:3] == [x["seed"], "fixed", 8]
        n[28]["mode"] = 4; n[20]["widgets_values"][0] = f"flex_control/{name(x)}"; assert len(diff(o, w)) == 2; g = O / "wf" / f"{name(x)}.json"; g.write_text(json.dumps(w)); plan.append(dict(file=str(g), step=0, prompt_id=f"{x['id']}_{x['arm']}", seed=x["seed"]))
    assert len(plan) == 12; (O / "plan.json").write_text(json.dumps(plan)); print("CONTROL_WORKFLOWS_OK 12"); sys.exit()
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
from PIL import Image, ImageDraw, ImageFont
C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"; info = P.get(B + "/object_info"); O = W / "result"; [(O / d).mkdir(parents=True, exist_ok=True) for d in ("png", "faces", "sheets")]; F = ImageFont.load_default(size=26); T = Path("/workspace/flex_test")
rows = {r["prompt_id"]: r for r in map(json.loads, (W / "run/results.jsonl").read_text().splitlines())}; assert len(rows) == 12; base, man, got = None, [], {}
ref = json.load(open(next((T / "run/sent").glob("*s096*.json"))))   # a job of the earlier test: must equal ours apart from the bypassed LoRA
def norm(j):
    j = copy.deepcopy(j); [v.pop("_meta", 0) for v in j.values()]; j["7"]["inputs"].pop("seed"); j["4"]["inputs"].pop("text"); j["20"]["inputs"].pop("filename_prefix"); return j
for x in c:
    k = name(x); r = rows[f"{x['id']}_{x['arm']}"]; j = json.load(open(W / "run/sent" / f"{k}.json")); L = [(n, v["inputs"]) for n, v in j.items() if "Lora" in v["class_type"]]; s = j["7"]["inputs"]
    assert r["status"] == "success" and len(L) == 1 and (L[0][1]["lora_name"], L[0][1]["strength_model"]) == (EL, 0.6) and "28" not in j and L[0][1]["model"][0] == "1" and "Q1r4" not in json.dumps(j) and s["seed"] == x["seed"] and j["4"]["inputs"]["text"] == x["prompt"]
    m = norm(j); q = norm(ref); q.pop("28"); q[L[0][0]]["inputs"]["model"] = ["1", 0]; assert m == q, k
    o = r["outputs"][0]; f = O / "png" / f"{k}.png"; shutil.copyfile(C / "output" / o["subfolder"] / o["filename"], f); shutil.copyfile(f, C / f"input/insta/{k}.png"); g = None
    try: h = P.run(B, P.crop_prompt(info, f"insta/{k}.png", f"insta_faces/{k}")); z = [i for v in h["outputs"].values() for i in v.get("images", [])][0]; g = O / "faces" / f"{k}.png"; shutil.copyfile(C / "output" / z["subfolder"] / z["filename"], g)
    except Exception: print("no face crop", k)
    got[x["id"], x["arm"][0]] = (f, g); man.append(dict(x, seconds=r["seconds"], file=f.name, sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
def sheet(cells, w, h, out):
    Z = Image.new("RGB", (4 * w + 24, h + 42), (12, 12, 12)); d = ImageDraw.Draw(Z)
    for i, (l, p) in enumerate(cells):
        d.text((i * (w + 8) + 8, 6), l, fill=(255, 210, 0), font=F)
        if p and Path(p).exists(): z = Image.open(p).convert("RGB"); q = min(w / z.width, h / z.height); z = z.resize((round(z.width * q), round(z.height * q)), Image.LANCZOS); Z.paste(z, (i * (w + 8), 42))
    Z.save(out, quality=91)
for x in OLD:
    i = x["id"]; old = lambda d, a: T / "result" / d / f"FLEX_{i}_{a}_c1500_s{x['seed']}.png"
    for d, n, w, h in (("png", 0, 768, 960), ("faces", 1, 560, 560)):
        sheet([("Qira LoRA 0.80", old(d, "s080")), ("Qira LoRA 0.96", old(d, "s096")), ("No Qira LoRA, same prompt", got[i, "A"][n]), ("No Qira LoRA, short prompt", got[i, "B"][n])], w, h, O / "sheets" / f"control_{i}{'_faces' * n}.jpg")
(O / "manifest.json").write_text(json.dumps(man, indent=1)); print("CONTROL_PROOF_OK 12: Qira LoRA absent; graph otherwise equal to the flexibility test;", round(sum(m["seconds"] for m in man)), "s")
