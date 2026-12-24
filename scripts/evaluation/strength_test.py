#!/usr/bin/env python3
"""Controlled 24-image test at checkpoint 1500: strengths 0.80/0.90/0.96 x seeds 101/202 x 4 prompts, '25-year-old woman' in the 3 Qira prompts, control prompt unchanged.
  strength_test.py build OUT | strength_test.py sheets OUT"""
import copy, hashlib, json, shutil, sys
from pathlib import Path
O = Path("/workspace/acfs/workflows/original/260713_MICKMUMPITZ_KREA-2-IMG_1-0.json"); E = Path(sys.argv[2]); OLD = Path("/workspace/qira-run/eval1"); L = "qira/Q1r4V4l3n_krea2_v1_000001500.safetensors"
base = json.load(open("configs/eval_prompts_v1.json"))["prompts"]; S = [0.80, 0.90, 0.96]; seeds = [101, 202]; T = {}
for k in ("01_neutral", "04_anger", "03_sad"): T[k] = base[k].replace("Q1r4V4l3n, a woman,", "Q1r4V4l3n, a 25-year-old woman,"); assert T[k] != base[k]
T["16_leak_blonde"] = base["16_leak_blonde"]; key = lambda p, s, d: f"{p}_{round(s * 100)}_s{d}"
if sys.argv[1] == "build":
    raw = O.read_bytes(); assert hashlib.sha256(raw).hexdigest() == "e36c85f2a15f5ce0a701af4db1f5cfe85f4bdad7e205609831dc5580fefbe8af"; plan = []; (E / "workflows").mkdir(parents=True, exist_ok=True)
    for s in S:
        for p, t in T.items():
            for d in seeds:
                w = json.loads(raw); N = {n["id"]: n["widgets_values"] for n in w["nodes"] if n.get("widgets_values")}; N[1][0] = "krea2_turbo_fp8_scaled.safetensors"; N[28][:2] = [L, s]; N[4][0] = t; N[7][:2] = [d, "fixed"]; N[20][0] = f"qira_eval2/{key(p, s, d)}"
                f = E / "workflows" / f"e2_{key(p, s, d)}.json"; f.write_text(json.dumps(w)); plan.append({"file": str(f), "step": 1500, "prompt_id": f"{p}_{round(s * 100)}", "seed": d})
    assert len(plan) == 24; (E / "workflows/plan.json").write_text(json.dumps(plan, indent=1)); print("WORKFLOWS_OK", len(plan)); sys.exit()
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
B = "http://127.0.0.1:8388"; C = Path("/workspace/acfs-env/ComfyUI"); info = P.get(B + "/object_info"); R = {(r["prompt_id"], r["seed"]): r for r in map(json.loads, (E / "run/results.jsonl").read_text().splitlines())}; assert len(R) == 24
for d in ("images", "faces", "sheets", "review"): (E / d).mkdir(exist_ok=True)
ref = json.load(open(OLD / "run/sent/e1_1500_01_neutral_s101.json")); old = lambda p, d: OLD / "images" / f"1500_{p}_s{d}.png"
for s in S:
    for p, t in T.items():
        for d in seeds:
            k = key(p, s, d); r = R[(f"{p}_{round(s * 100)}", d)]; j = json.load(open(E / "run/sent" / f"e2_{k}.json")); a = j["28"]["inputs"]; assert r["status"] == "success" and a["lora_name"] == L and abs(a["strength_model"] - s) < 1e-9 and j["7"]["inputs"]["seed"] == d and j["4"]["inputs"]["text"] == t
            x, y = copy.deepcopy(j), copy.deepcopy(ref)                                  # everything else identical to the previous evaluation's job
            for q in (x, y): q["28"]["inputs"].pop("strength_model"); q["4"]["inputs"].pop("text"); q["7"]["inputs"].pop("seed"); q["20"]["inputs"].pop("filename_prefix"); [n.pop("_meta", 0) for n in q.values()]
            assert x == y, k; assert sum("lora" in n["class_type"].lower() for n in j.values()) == sum("lora" in n["class_type"].lower() for n in ref.values())
            o = r["outputs"][0]; f = E / "images" / f"{k}.png"; shutil.copyfile(C / "output" / o["subfolder"] / o["filename"], f); shutil.copyfile(f, C / f"input/qira/ev2_{k}.png")
            try: g = P.run(B, P.crop_prompt(info, f"qira/ev2_{k}.png", f"qira/ev2_faces/{k}")); m = [i for v in g["outputs"].values() for i in v.get("images", [])][0]; shutil.copyfile(C / "output" / m["subfolder"] / m["filename"], E / "faces" / f"{k}.png")
            except Exception: print("no face crop", k)
print("PROOF_24: strength, seed, prompt and LoRA correct; all other job settings identical to evaluation 1")
for d in seeds: print("control repeat at 0.96, seed", d, "max pixel difference to evaluation 1:", int(np.abs(np.asarray(Image.open(E / "images" / f"{key('16_leak_blonde', 0.96, d)}.png").convert("RGB")).astype(int) - np.asarray(Image.open(old("16_leak_blonde", d)).convert("RGB")).astype(int)).max()))
mf = json.load(open("/workspace/qira-run/dataset/batch1/images/manifest.json"))["face_crops"]["ORIGINAL"]
def fit(p, w, h):
    t = Image.new("RGB", (w, h), (35, 35, 35))
    if Path(p).exists(): i = Image.open(p).convert("RGB"); z = min(w / i.width, h / i.height); i = i.resize((round(i.width * z), round(i.height * z)), Image.LANCZOS); t.paste(i, ((w - i.width) // 2, (h - i.height) // 2))
    return t
f1, f2 = ImageFont.load_default(size=26), ImageFont.load_default(size=15)
for n, p in enumerate(T, 1):
    col = [("previous 0.96", lambda d, p=p: (old(p, d), OLD / "faces" / f"1500_{p}_s{d}.png"))] + [(f"{s:.2f}", lambda d, s=s, p=p: (E / "images" / f"{key(p, s, d)}.png", E / "faces" / f"{key(p, s, d)}.png")) for s in S]
    X = Image.new("RGB", (4 * 640 + 520, 2 * 960 + 50), (15, 15, 15)); q = ImageDraw.Draw(X); q.text((10, 8), f"#{n}  {p[3:]}   checkpoint 1500", fill=(255, 210, 0), font=f1); X.paste(fit(mf, 510, 510), (2565, 90)); q.text((2570, 56), "C5 master", fill=(90, 220, 110), font=f1)
    V = Image.new("RGB", (858, 858)); Y = Image.new("RGB", (858, 984)); v, y2 = ImageDraw.Draw(V), ImageDraw.Draw(Y); V.paste(fit(mf, 284, 284), (572, 572)); v.text((576, 574), "C5 master", fill=(90, 220, 110), font=f2)
    for r, d in enumerate(seeds):
        for c, (lab, get) in enumerate(col):
            a, b = get(d); x, y = c * 640, 50 + r * 960; X.paste(fit(a, 632, 356), (x, y + 34)); X.paste(fit(b, 560, 560), (x + 36, y + 394)); q.text((x + 6, y + 2), f"{lab}  seed {d}", fill=(255, 210, 0), font=f1)
            i = r * 4 + c; V.paste(fit(b, 284, 284), (i % 3 * 286, i // 3 * 286)); v.text((i % 3 * 286 + 4, i // 3 * 286 + 2), f"{lab} s{d}", fill=(255, 210, 0), font=f2); Y.paste(fit(a, 428, 241), (r * 430, c * 246)); y2.text((r * 430 + 4, c * 246 + 2), f"{lab} s{d}", fill=(255, 210, 0), font=f2)
    X.save(E / "sheets" / f"{n}_{p[3:]}.jpg", quality=93); V.save(E / "review" / f"f{n}.png"); Y.save(E / "review" / f"i{n}.png")
print("SHEETS_OK", len(T))
