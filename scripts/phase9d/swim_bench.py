#!/usr/bin/env python3
"""Swimwear photography benchmark: checkpoint 1500, character strength 0.80/0.96/1.00, no Elusarca, 3 views, one seed = 9 images.
Owner's prompt verbatim ("Qira" -> trigger) + one view sentence + one framing sentence.   swim_bench.py config | build [ACFS OUT] | post"""
import copy, hashlib, json, shutil, subprocess, sys
from pathlib import Path
from prep import LORA, diff
R = Path(__file__).resolve().parents[2]; CFG = R / "configs/swim_benchmark.json"; W = Path("/workspace/p9dq_swim"); SEED = 2612291; ARMS = {"s080": 0.80, "s096": 0.96, "s100": 1.00}
OWNER = "Q1r4V4l3n, a 25-year-old adult woman with a naturally curvy hourglass figure, full rounded bust, defined waist, proportionately wide hips and balanced thighs. Wearing a solid blue two-piece bikini with a supportive unpadded top and classic-cut bottoms. Natural standing posture, relaxed arms, soft daylight, plain neutral background, realistic smartphone photography, natural skin texture."
VIEW = {"front": "Straight frontal view: she stands facing the camera, looking into the lens.", "side": "True side profile view: her whole body and face are turned ninety degrees to the left, seen exactly from the side, looking straight ahead, not at the camera.", "three_quarter": "Three-quarter view: her body is turned about forty-five degrees to the left, her face turned the same way, eyes towards the camera."}
FRAME = "Framed from just above her head to her knees, camera level at waist height, her body centred, calm neutral expression."
if sys.argv[1] == "config": CFG.write_text(json.dumps(dict(checkpoint=1500, seed=SEED, strengths=ARMS, elusarca=None, steps=8, width=960, height=1280, prompts={v: f"{OWNER} {t} {FRAME}" for v, t in VIEW.items()}), indent=1)); print("CONFIG_OK"); sys.exit()
c = json.load(open(CFG)); key = lambda v, a: f"SWIM_{v}_{a}_c1500_s{SEED}"
if sys.argv[1] == "build":
    A = Path(sys.argv[2] if len(sys.argv) > 2 else "/workspace/acfs").resolve(); O = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else W; (O / "wf").mkdir(parents=True, exist_ok=True); plan = []
    t = json.load(open(A / "configs/phase9d_text_prompts.json")); x = dict(t["images"][0], width=960, height=1280, seed=SEED); x.pop("extra_lora"); t["images"] = [dict(x, id=f"V_{v}", prompt=p) for v, p in c["prompts"].items()]; f = O / "cfg.json"; f.write_text(json.dumps(t))
    subprocess.run([sys.executable, str(A / "scripts/eval/make_krea_7a_workflows.py"), "--repo", str(A), "--out", str(O / "f05"), "--config", str(f), "--tag", "phase9d"], check=True, stdout=subprocess.DEVNULL); src = [json.loads(Path(q["file"]).read_text()) for q in json.load(open(O / "f05/plan.json"))]
    for a, st in ARMS.items():
        for v, o in zip(c["prompts"], src):
            w = copy.deepcopy(o); V = lambda i: next(n for n in w["nodes"] if n["id"] == i)["widgets_values"]; assert V(7)[:3] == [SEED, "fixed", 8] and V(4)[0] == c["prompts"][v]; V(28)[:2] = [LORA.format(1500), st]; V(20)[0] = f"qira_swim/{key(v, a)}"; assert len(diff(o, w)) == 2 + (st != 0.96)
            assert sum("Lora" in n["type"] for n in w["nodes"]) == 1; g = O / "wf" / f"{key(v, a)}.json"; g.write_text(json.dumps(w)); plan.append(dict(file=str(g), step=1500, prompt_id=f"{v}_{a}", seed=SEED))
    assert len(plan) == 9; (O / "plan.json").write_text(json.dumps(plan)); print("SWIM_WORKFLOWS_OK 9"); sys.exit()
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
from PIL import Image, ImageDraw, ImageFont
C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"; info = P.get(B + "/object_info"); O = W / "result"; O.mkdir(exist_ok=True); rows = {r["prompt_id"]: r for r in map(json.loads, (W / "run/results.jsonl").read_text().splitlines())}; assert len(rows) == 9; im, fc, base = {}, {}, None
for v in VIEW:
    for a, st in ARMS.items():
        k = key(v, a); r = rows[f"{v}_{a}"]; j = json.load(open(W / "run/sent" / f"{k}.json")); assert r["status"] == "success" and j["28"]["inputs"]["lora_name"] == LORA.format(1500) and j["28"]["inputs"]["strength_model"] == st and sum("Lora" in x["class_type"] for x in j.values()) == 1 and j["7"]["inputs"]["seed"] == SEED and j["7"]["inputs"]["steps"] == 8 and j["4"]["inputs"]["text"] == c["prompts"][v]
        j["28"]["inputs"].pop("strength_model"); j["20"]["inputs"].pop("filename_prefix"); j["4"]["inputs"].pop("text"); [x.pop("_meta", 0) for x in j.values()]; base = base or j; assert base == j, k
        x = r["outputs"][0]; im[v, a] = O / f"{k}.png"; shutil.copyfile(C / "output" / x["subfolder"] / x["filename"], im[v, a]); shutil.copyfile(im[v, a], C / f"input/p9dq/{k}.png"); fc[v, a] = O / f"{k}_face.png"
        try: h = P.run(B, P.crop_prompt(info, f"p9dq/{k}.png", f"p9dq_faces/{k}")); m = [i for q in h["outputs"].values() for i in q.get("images", [])][0]; shutil.copyfile(C / "output" / m["subfolder"] / m["filename"], fc[v, a])
        except Exception: print("no face crop", k)
F = ImageFont.load_default(size=24); N = {"s080": "0.80", "s096": "0.96", "s100": "1.00"}
def sheet(cells, w, h, out):
    S = Image.new("RGB", (4 * (w + 8), h + 40), (12, 12, 12)); d = ImageDraw.Draw(S)
    for i, (l, p) in enumerate(cells):
        d.text((i * (w + 8) + 8, 7), l, fill=(255, 210, 0), font=F)
        if Path(p).exists(): z = Image.open(p).convert("RGB"); q = min(w / z.width, h / z.height); z = z.resize((round(z.width * q), round(z.height * q)), Image.LANCZOS); S.paste(z, (i * (w + 8), 38))
    S.save(out, quality=94)
for v in VIEW:
    t = v.replace("_", " "); sheet([("C5 master (front only)", "/workspace/p9dq/inputs/master_QIRA_C5_final.png")] + [(f"{t}, strength {N[a]}", im[v, a]) for a in ARMS], 720, 960, O / f"Qira_swim_{v}.jpg"); sheet([("C5 master", "/workspace/p9dq/result/faces/MASTER.png")] + [(f"{t}, strength {N[a]}", fc[v, a]) for a in ARMS], 480, 480, O / f"Qira_swim_{v}_faces.jpg")
(O / "images.sha256").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in im.values())); print("SWIM_PROOF_OK 9: only strength and view text differ")
