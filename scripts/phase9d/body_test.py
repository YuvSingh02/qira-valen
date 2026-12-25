#!/usr/bin/env python3
"""Body wording test: 3 images, checkpoint 1500 @0.80 + Elusarca 0.60, F05's text-only workflow, same seed, pose and outfit as the C5 master; ONLY the body sentence differs.
  body_test.py config | build | post"""
import copy, hashlib, json, shutil, subprocess, sys
from pathlib import Path
from prep import LORA, STRENGTH, diff
R = Path(__file__).resolve().parents[2]; A = Path("/workspace/acfs"); W = Path("/workspace/p9dq_body"); CFG = R / "configs/body_wording_test.json"; SEED = 2612291
ID = "Q1r4V4l3n, a beautiful fictional 25-year-old woman with long, voluminous dark chocolate brown hair in loose waves with loose curtain bangs, bright hazel-green eyes, fair, warm natural complexion and soft facial features. "
BODY = {"A": "She has a naturally fuller bust, a defined waist, proportionately wider hips and a rounded, balanced hourglass silhouette, with realistic anatomical proportions. ",
        "B": "She has a curvy hourglass figure: a full, rounded bust, a narrow, clearly defined waist and wide rounded hips, with realistic anatomical proportions. ",
        "C": "She has a very curvy hourglass figure: a large, full, rounded natural bust, a narrow, clearly defined waist and wide rounded hips, with realistic anatomical proportions. "}
SCENE = ("Preserve her established facial identity. Minimal makeup, natural lips, realistic skin texture. She stands facing the camera in a relaxed posture, arms loose at her sides and slightly away from her body, looking into the lens with a calm, confident expression and the hint of a smile. "
         "The frame runs from just above her head to mid-thigh, camera level at chest height, her body centred. She wears a fitted opaque oatmeal-coloured scoop-neck tank top tucked into fitted high-waisted sage green leggings. Plain light grey wall, soft natural daylight from a large window at the left. ")
QB = (lambda p: p[p.index("Casual photo taken with"):])(json.load(open(R / "configs/phase9d_recreation_prompts.json"))["images"][0]["prompt"])
if sys.argv[1] == "config":
    CFG.write_text(json.dumps(dict(checkpoint=1500, seed=SEED, width=960, height=1280, body=BODY, images={k: ID + b + SCENE + QB for k, b in BODY.items()}), indent=1)); print("CONFIG_OK"); sys.exit()
c = json.load(open(CFG)); key = lambda k: f"BODY_{k}_c1500_s{SEED}"
if sys.argv[1] == "build":
    a = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else A; w0 = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else W; w0.mkdir(parents=True, exist_ok=True); t = json.load(open(a / "configs/phase9d_text_prompts.json")); t["images"] = [dict(t["images"][0], id=f"BODY_{k}", seed=SEED, width=960, height=1280, prompt=p) for k, p in c["images"].items()]
    (w0 / "cfg.json").write_text(json.dumps(t)); subprocess.run([sys.executable, str(a / "scripts/eval/make_krea_7a_workflows.py"), "--repo", str(a), "--out", str(w0 / "f05"), "--config", str(w0 / "cfg.json"), "--tag", "phase9d"], check=True); plan = []; (w0 / "wf").mkdir(exist_ok=True)
    for q, k in zip(json.load(open(w0 / "f05/plan.json")), c["images"]):
        o = json.loads(Path(q["file"]).read_text()); w = copy.deepcopy(o); V = lambda i: next(n for n in w["nodes"] if n["id"] == i)["widgets_values"]; V(28)[:2] = [LORA.format(1500), STRENGTH]; V(20)[0] = f"qira_body/{key(k)}"; assert len(diff(o, w)) == 3
        f = w0 / "wf" / f"{key(k)}.json"; f.write_text(json.dumps(w)); plan.append(dict(file=str(f), step=1500, prompt_id=k, seed=SEED))
    assert len(plan) == 3; (w0 / "plan.json").write_text(json.dumps(plan)); print("BODY_WORKFLOWS_OK 3"); sys.exit()
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
from PIL import Image, ImageDraw, ImageFont
C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"; info = P.get(B + "/object_info"); O = W / "result"; O.mkdir(exist_ok=True); rows = [json.loads(l) for l in (W / "run/results.jsonl").read_text().splitlines()]; assert len(rows) == 3; jobs = {}; im = {}; fc = {}
for r in rows:
    k = r["prompt_id"]; s = json.load(open(W / "run/sent" / f"{key(k)}.json")); assert r["status"] == "success" and s["28"]["inputs"]["lora_name"] == LORA.format(1500) and s["28"]["inputs"]["strength_model"] == 0.8 and s["4"]["inputs"]["text"] == c["images"][k] and s["7"]["inputs"]["seed"] == SEED
    s["4"]["inputs"].pop("text"); s["20"]["inputs"].pop("filename_prefix"); [n.pop("_meta", 0) for n in s.values()]; jobs[k] = s; x = r["outputs"][0]; im[k] = O / f"{key(k)}.png"; shutil.copyfile(C / "output" / x["subfolder"] / x["filename"], im[k]); shutil.copyfile(im[k], C / f"input/p9dq/{key(k)}.png")
    h = P.run(B, P.crop_prompt(info, f"p9dq/{key(k)}.png", f"p9dq_faces/{key(k)}")); m = [i for v in h["outputs"].values() for i in v.get("images", [])][0]; fc[k] = O / f"{key(k)}_face.png"; shutil.copyfile(C / "output" / m["subfolder"] / m["filename"], fc[k])
assert jobs["A"] == jobs["B"] == jobs["C"]; F = lambda n: ImageFont.load_default(size=n)
def sheet(cells, w, h, out):
    S = Image.new("RGB", (4 * (w + 8), h + 40), (12, 12, 12)); d = ImageDraw.Draw(S)
    for i, (l, p) in enumerate(cells): z = Image.open(p).convert("RGB"); z.thumbnail((w, h), Image.LANCZOS); S.paste(z, (i * (w + 8) + (w - z.width) // 2, 38)); d.text((i * (w + 8) + 8, 7), l, fill=(255, 210, 0), font=F(24))
    S.save(out, quality=94)
L = {"A": "A: current wording", "B": "B: fuller", "C": "C: fullest"}
sheet([("C5 master", "/workspace/p9dq/inputs/master_QIRA_C5_final.png")] + [(L[k], im[k]) for k in "ABC"], 720, 960, O / "Qira_body_test.jpg"); sheet([("C5 master", "/workspace/p9dq/result/faces/MASTER.png")] + [(L[k], fc[k]) for k in "ABC"], 500, 500, O / "Qira_body_test_faces.jpg")
(O / "images.sha256").write_text("".join(f"{hashlib.sha256(im[k].read_bytes()).hexdigest()}  {im[k].name}\n" for k in "ABC")); print("BODY_PROOF_OK: only the body sentence differs")
