#!/usr/bin/env python3
"""Short prompts WITH the Qira LoRA: 6 scenarios x 0.80 / 0.96, same seeds. Only the trigger is added to the short prompts of control.py.
short_lora.py config | build ACFS OUT | post"""
import copy, hashlib, json, shutil, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "scripts/phase9d")); from prep import LORA, diff
CFG = R / "configs/short_lora.json"; W = Path("/workspace/short_lora"); EL = "krea/style/krea-smartphone-photo-slider.safetensors"; ARMS = {"s080": 0.80, "s096": 0.96}
B0 = [x for x in json.load(open(R / "configs/flex_control.json"))["images"] if x["arm"] == "B_short_prompt"]; T = "Q1r4V4l3n, "
if sys.argv[1] == "config":
    s = []
    for x in B0:
        p = x["prompt"].replace("of a 25-year-old woman", f"of {T}a 25-year-old woman", 1); assert p.replace(T, "") == x["prompt"] and p.count(T) == 1; s.append(dict(id=x["id"], seed=x["seed"], prompt=p))
    CFG.write_text(json.dumps(dict(checkpoint=1500, strengths=ARMS, elusarca=0.6, steps=8, cfg=1, sampler="er_sde", scheduler="simple", grain=0.02, width=1024, height=1280, budget=12, scenarios=s), indent=1)); print("CONFIG_OK", len(s)); sys.exit()
c = json.load(open(CFG))["scenarios"]; name = lambda x, a: f"SHORT_{x['id']}_{a}_c1500_s{x['seed']}"
if sys.argv[1] == "build":
    A, O = Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(); (O / "wf").mkdir(parents=True, exist_ok=True); t = json.load(open(A / "configs/phase9d_text_prompts.json")); b = t["images"][0]; assert b["steps"] == 8 and b["extra_lora"] == {"name": EL, "strength": 0.6}
    t["images"] = [dict(b, id=x["id"], prompt=x["prompt"], seed=x["seed"], width=1024, height=1280) for x in c]; f = O / "cfg.json"; f.write_text(json.dumps(t)); plan = []
    subprocess.run([sys.executable, str(A / "scripts/eval/make_krea_7a_workflows.py"), "--repo", str(A), "--out", str(O / "f05"), "--config", str(f), "--tag", "phase9d"], check=True, stdout=subprocess.DEVNULL)
    for x, q in zip(c, json.load(open(O / "f05/plan.json"))):
        o = json.loads(Path(q["file"]).read_text())
        for a, st in ARMS.items():
            w = copy.deepcopy(o); V = lambda i: next(n for n in w["nodes"] if n["id"] == i)["widgets_values"]; assert V(7)[:3] == [x["seed"], "fixed", 8] and V(4)[0] == x["prompt"]
            V(28)[:2] = [LORA.format(1500), st]; V(20)[0] = f"short_lora/{name(x, a)}"; assert len(diff(o, w)) == 2 + (st != 0.96)
            g = O / "wf" / f"{name(x, a)}.json"; g.write_text(json.dumps(w)); plan.append(dict(file=str(g), step=1500, prompt_id=f"{x['id']}_{a}", seed=x["seed"]))
    assert len(plan) == 12; (O / "plan.json").write_text(json.dumps(plan)); print("SHORT_WORKFLOWS_OK 12"); sys.exit()
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
from PIL import Image, ImageDraw, ImageFont
C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"; info = P.get(B + "/object_info"); O = W / "result"; [(O / d).mkdir(parents=True, exist_ok=True) for d in ("png", "faces", "sheets")]; F = ImageFont.load_default(size=26); X1, X2 = Path("/workspace/flex_test"), Path("/workspace/flex_control")
rows = {r["prompt_id"]: r for r in map(json.loads, (W / "run/results.jsonl").read_text().splitlines())}; assert len(rows) == 12; man, got = [], {}
for x in c:
    for a, st in ARMS.items():
        k = name(x, a); r = rows[f"{x['id']}_{a}"]; j = json.load(open(W / "run/sent" / f"{k}.json")); ref = json.load(open(X1 / "run/sent" / f"FLEX_{x['id']}_{a}_c1500_s{x['seed']}.json")); assert r["status"] == "success" and j["28"]["inputs"]["strength_model"] == st and j["4"]["inputs"]["text"] == x["prompt"]
        for q in (j, ref): q["4"]["inputs"].pop("text"); q["20"]["inputs"].pop("filename_prefix"); [v.pop("_meta", 0) for v in q.values()]
        assert j == ref, k   # seed, strength, LoRAs, sampler, size: identical to the earlier long-prompt job
        o = r["outputs"][0]; f = O / "png" / f"{k}.png"; shutil.copyfile(C / "output" / o["subfolder"] / o["filename"], f); shutil.copyfile(f, C / f"input/insta/{k}.png"); g = None
        try: h = P.run(B, P.crop_prompt(info, f"insta/{k}.png", f"insta_faces/{k}")); z = [i for v in h["outputs"].values() for i in v.get("images", [])][0]; g = O / "faces" / f"{k}.png"; shutil.copyfile(C / "output" / z["subfolder"] / z["filename"], g)
        except Exception: print("no face crop", k)
        got[x["id"], a] = (f, g); man.append(dict(id=x["id"], strength=st, seed=x["seed"], prompt=x["prompt"], seconds=r["seconds"], file=f.name, sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
def sheet(cells, w, h, out):
    Z = Image.new("RGB", (3 * w + 16, 2 * (h + 46)), (12, 12, 12)); d = ImageDraw.Draw(Z)
    for i, (l, p) in enumerate(cells):
        x0, y0 = i % 3 * (w + 8), i // 3 * (h + 46); d.text((x0 + 8, y0 + 6), l, fill=(255, 210, 0), font=F)
        if p and Path(p).exists(): z = Image.open(p).convert("RGB"); q = min(w / z.width, h / z.height); z = z.resize((round(z.width * q), round(z.height * q)), Image.LANCZOS); Z.paste(z, (x0, y0 + 42))
    Z.save(out, quality=90)
for x in c:
    i, s = x["id"], x["seed"]; old = lambda d, a: X1 / "result" / d / f"FLEX_{i}_{a}_c1500_s{s}.png"
    for d, n, w, h, m in (("png", 0, 768, 960, "/workspace/p9dq/inputs/master_QIRA_C5_final.png"), ("faces", 1, 560, 560, "/workspace/p9dq/result/faces/MASTER.png")):
        sheet([("C5 master", m), ("Long prompt, LoRA 0.80", old(d, "s080")), ("Long prompt, LoRA 0.96", old(d, "s096")), ("Short prompt, no Qira LoRA", X2 / "result" / d / f"CTRL_{i}_B_short_prompt_s{s}.png"), ("NEW: short prompt, LoRA 0.80", got[i, "s080"][n]), ("NEW: short prompt, LoRA 0.96", got[i, "s096"][n])], w, h, O / "sheets" / f"short_{i}{'_faces' * n}.jpg")
(O / "manifest.json").write_text(json.dumps(man, indent=1)); print("SHORT_PROOF_OK 12: every job equals its long-prompt twin except prompt and name;", round(sum(m["seconds"] for m in man)), "s")
