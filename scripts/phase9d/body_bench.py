#!/usr/bin/env python3
"""Body-proportion benchmark: checkpoint 1500, character strength 0.80/0.96/1.00 without Elusarca + control 0.80 with Elusarca 0.60, 3 seeds = 12 images.
One prompt for all. F05's unchanged text-only builder makes both graphs.   body_bench.py config | build [ACFS OUT] | post"""
import copy, hashlib, json, shutil, subprocess, sys
from pathlib import Path
from prep import LORA, diff
R = Path(__file__).resolve().parents[2]; CFG = R / "configs/body_benchmark.json"; W = Path("/workspace/p9dq_bench"); SEEDS = [2612291, 2612301, 2612311]; ARMS = {"s080": (0.80, False), "s096": (0.96, False), "s100": (1.00, False), "s080_elus": (0.80, True)}
if sys.argv[1] == "config":
    p = json.load(open(R / "configs/body_wording_test.json")); b = "She has a naturally curvy hourglass figure, a full rounded bust, a narrow defined waist, wider rounded hips and proportionately balanced thighs. "
    CFG.write_text(json.dumps(dict(checkpoint=1500, seeds=SEEDS, arms={k: dict(character=s, elusarca=0.6 if e else None) for k, (s, e) in ARMS.items()}, steps=8, width=960, height=1280, body=b, prompt=p["images"]["B"].replace(p["body"]["B"], b)), indent=1)); assert b in json.load(open(CFG))["prompt"]; print("CONFIG_OK"); sys.exit()
c = json.load(open(CFG)); key = lambda a, s: f"BENCH_{a}_c1500_s{s}"
if sys.argv[1] == "build":
    A = Path(sys.argv[2] if len(sys.argv) > 2 else "/workspace/acfs").resolve(); O = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else W; (O / "wf").mkdir(parents=True, exist_ok=True); plan = []
    for el in (False, True):
        t = json.load(open(A / "configs/phase9d_text_prompts.json")); x = dict(t["images"][0], width=960, height=1280, prompt=c["prompt"]); x.pop("extra_lora") if not el else None; t["images"] = [dict(x, id=f"B{s}", seed=s) for s in SEEDS]; f = O / f"cfg_{el}.json"; f.write_text(json.dumps(t))
        subprocess.run([sys.executable, str(A / "scripts/eval/make_krea_7a_workflows.py"), "--repo", str(A), "--out", str(O / f"f05_{el}"), "--config", str(f), "--tag", "phase9d"], check=True, stdout=subprocess.DEVNULL); src = [json.loads(Path(q["file"]).read_text()) for q in json.load(open(O / f"f05_{el}/plan.json"))]
        for a, (st, e) in ARMS.items():
            if e != el: continue
            for s, o in zip(SEEDS, src):
                w = copy.deepcopy(o); V = lambda i: next(n for n in w["nodes"] if n["id"] == i)["widgets_values"]; assert V(7)[:3] == [s, "fixed", 8]; V(28)[:2] = [LORA.format(1500), st]; V(20)[0] = f"qira_bench/{key(a, s)}"; assert len(diff(o, w)) == 2 + (st != 0.96)   # F05 already used 0.96
                assert sum("Lora" in n["type"] for n in w["nodes"]) == 1 + el; g = O / "wf" / f"{key(a, s)}.json"; g.write_text(json.dumps(w)); plan.append(dict(file=str(g), step=1500, prompt_id=f"{a}_{s}", seed=s, arm=a))
    assert len(plan) == 12; (O / "plan.json").write_text(json.dumps(plan)); print("BENCH_WORKFLOWS_OK 12"); sys.exit()
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
from PIL import Image, ImageDraw, ImageFont
C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"; info = P.get(B + "/object_info"); O = W / "result"; O.mkdir(exist_ok=True); rows = {r["prompt_id"]: r for r in map(json.loads, (W / "run/results.jsonl").read_text().splitlines())}; assert len(rows) == 12; im, fc, base = {}, {}, {}
for a, (st, e) in ARMS.items():
    for s in SEEDS:
        k = key(a, s); r = rows[f"{a}_{s}"]; j = json.load(open(W / "run/sent" / f"{k}.json")); L = {n: x["inputs"] for n, x in j.items() if "Lora" in x["class_type"]}; assert r["status"] == "success" and j["28"]["inputs"]["lora_name"] == LORA.format(1500) and j["28"]["inputs"]["strength_model"] == st and len(L) == 1 + e and j["7"]["inputs"]["seed"] == s and j["4"]["inputs"]["text"] == c["prompt"]
        if e: assert [x["strength_model"] for n, x in L.items() if n != "28"] == [0.6]
        j["28"]["inputs"].pop("strength_model"); j["20"]["inputs"].pop("filename_prefix"); j["7"]["inputs"].pop("seed"); [x.pop("_meta", 0) for x in j.values()]; assert base.setdefault(e, j) == j, k
        x = r["outputs"][0]; im[a, s] = O / f"{k}.png"; shutil.copyfile(C / "output" / x["subfolder"] / x["filename"], im[a, s]); shutil.copyfile(im[a, s], C / f"input/p9dq/{k}.png"); h = P.run(B, P.crop_prompt(info, f"p9dq/{k}.png", f"p9dq_faces/{k}")); m = [i for v in h["outputs"].values() for i in v.get("images", [])][0]; fc[a, s] = O / f"{k}_face.png"; shutil.copyfile(C / "output" / m["subfolder"] / m["filename"], fc[a, s])
F = ImageFont.load_default(size=24); N = {"s080": "0.80, no Elusarca", "s096": "0.96, no Elusarca", "s100": "1.00, no Elusarca", "s080_elus": "0.80 + Elusarca 0.60"}
def sheet(cells, w, h, out):
    S = Image.new("RGB", (5 * (w + 8), h + 40), (12, 12, 12)); d = ImageDraw.Draw(S)
    for i, (l, p) in enumerate(cells): z = Image.open(p).convert("RGB"); q = min(w / z.width, h / z.height); z = z.resize((round(z.width * q), round(z.height * q)), Image.LANCZOS); S.paste(z, (i * (w + 8), 38)); d.text((i * (w + 8) + 8, 7), l, fill=(255, 210, 0), font=F)
    S.save(out, quality=94)
for i, s in enumerate(SEEDS, 1):
    sheet([("C5 master", "/workspace/p9dq/inputs/master_QIRA_C5_final.png")] + [(N[a], im[a, s]) for a in ARMS], 720, 960, O / f"Qira_body_bench_seed{i}.jpg"); sheet([("C5 master", "/workspace/p9dq/result/faces/MASTER.png")] + [(N[a], fc[a, s]) for a in ARMS], 480, 480, O / f"Qira_body_bench_seed{i}_faces.jpg")
(O / "images.sha256").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in im.values())); print("BENCH_PROOF_OK 12: within each graph only strength and seed differ; prompt identical everywhere")
