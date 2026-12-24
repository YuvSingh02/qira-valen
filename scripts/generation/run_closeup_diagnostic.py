#!/usr/bin/env python3
"""Six one-variable tests of the CLOSE-FRONT pass. Default: build and check only. Generates ONLY with --run (owner approval needed)."""
from PIL import Image, ImageDraw, ImageFont
import copy, hashlib, json, shutil, sys, time
from pathlib import Path
R = Path("/workspace/qira-run"); O = R / "dataset/closeup_diagnostic"; C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"
cfg = json.load(open("configs/closeup_diagnostic.json")); S = json.load(open(R / "dataset/batch1/run/prompt_sent_by_editor.json"))["prompt"]
save = next(k for k, v in S.items() if v["class_type"] == "SaveImage" and v["inputs"]["images"][0].split(":")[0] == "2651")
keep, todo = set(), [save]
while todo:
    k = todo.pop()
    if k not in keep: keep.add(k); todo += [x[0] for x in S[k]["inputs"].values() if isinstance(x, list) and len(x) == 2 and str(x[0]) in S]
base = {k: S[k] for k in keep}; assert base["2651:616"]["inputs"]["noise_seed"] == cfg["seed"]; jobs = {}
for t in cfg["tests"]:
    p = copy.deepcopy(base)
    for n, kv in t["set"].items(): p[n]["inputs"].update(kv)
    d = {(n, i) for n in p for i in p[n]["inputs"] if p[n]["inputs"][i] != base[n]["inputs"][i]}
    assert d == {(n, i) for n, kv in t["set"].items() for i in kv} and len(t["set"]) == 1, (t["id"], d); jobs[t["id"]] = p; print(t["id"], t["variable"], "| changed:", sorted(d))
print("DIAGNOSTIC_PLAN_OK", len(jobs), "jobs,", len(base), "nodes each, one node changed per job, seed", cfg["seed"])
if "--run" not in sys.argv: print("NOTHING GENERATED"); sys.exit()
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); (O / "images").mkdir(parents=True, exist_ok=True); (O / "faces").mkdir(exist_ok=True); info = P.get(B + "/object_info"); res = []; proof = {}
ctrl = R / "dataset/batch1/images/CLOSE-FRONT.png"; guard = sha(ctrl)
def ex(h): return h["prompt"][2]                       # the job as the server stored and executed it
def refsize(p):                                        # Mick's crop+resize only (no sampling): the size the face reference really has
    k2, td = {}, ["562"]
    while td: k = td.pop(); k2[k] = p[k]; td += [x[0] for x in p[k]["inputs"].values() if isinstance(x, list) and x[0] not in k2]
    h = P.run(B, {**k2, "z": {"class_type": "SaveImage", "inputs": {"images": ["562", 0], "filename_prefix": "qira/diag/ref"}}}); im = h["outputs"]["z"]["images"][0]; return Image.open(C / "output" / im["subfolder"] / im["filename"]).size
for i, p in jobs.items():
    t0 = time.time(); h = P.run(B, p); assert h["status"]["status_str"] == "success", str(h["status"])[:900]
    e = ex(h); t = next(x for x in cfg["tests"] if x["id"] == i)
    d = sorted([n, a, base[n]["inputs"][a], e[n]["inputs"][a]] for n in e for a in e[n]["inputs"] if e[n]["inputs"][a] != base[n]["inputs"][a])
    assert set(e) == set(base) and {(x[0], x[1]) for x in d} == {(n, a) for n, kv in t["set"].items() for a in kv}, (i, d)
    assert not any(isinstance(x[3], list) for x in d), "a link still drives the changed input"
    proof[i] = {"variable": t["variable"], "executed_changes": d, "face_reference_px": refsize(e)}; print(i, "PROOF", t["variable"], [(x[0], x[1], str(x[2])[:24], "->", str(x[3])[:24]) for x in d], "face ref", proof[i]["face_reference_px"], flush=True)
    im = h["outputs"][save]["images"][0]; f = O / "images" / f"{i}.png"; shutil.copy(C / "output" / im["subfolder"] / im["filename"], f); shutil.copy(f, C / f"input/qira/diag_{i}.png")
    h = P.run(B, P.crop_prompt(info, f"qira/diag_{i}.png", f"qira/diag_faces/{i}")); im = h["outputs"]["3"]["images"][0]; shutil.copy(C / "output" / im["subfolder"] / im["filename"], O / "faces" / f"{i}.png")
    res.append({"id": i, "sha256": sha(f), "seconds": round(time.time() - t0, 1)}); print(res[-1], flush=True)
assert sha(ctrl) == guard; json.dump({"config": cfg, "results": res, "proof": proof}, open(O / "manifest.json", "w"), indent=1)
F = ImageFont.load_default(size=30); lab = {t["id"]: t["variable"] for t in cfg["tests"]}; CF = R / "dataset/closefront_seeds/faces"
T = [("C5 MASTER (enlarged)", R / "dataset/closefront_diagnosis/input_face_as_fed.png", CF / "MASTER.png"), ("ORIGINAL CLOSE-FRONT", ctrl, CF / "BATCH1.png")] + [(f"{i}  {lab[i]}", O / "images" / f"{i}.png", O / "faces" / f"{i}.png") for i in jobs]
w = 600; X = Image.new("RGB", (w * 4, 2 * (2 * w + 46)), (16, 16, 16)); D = ImageDraw.Draw(X)
for n, (t, a, b) in enumerate(T):
    x, y = n % 4 * w, n // 4 * (2 * w + 46); D.text((x + 8, y + 6), t, fill=(255, 210, 0), font=F)
    X.paste(Image.open(a).convert("RGB").resize((w - 4, w - 4), Image.LANCZOS), (x, y + 44)); X.paste(Image.open(a).convert("RGB").resize((1024, 1024), Image.LANCZOS).crop((212, 300, 808, 896)), (x, y + 44 + w))
X.save(O / "comparison.jpg", quality=94)
for n, (t, a, b) in enumerate(T): Image.open(a).convert("RGB").resize((1024, 1024), Image.LANCZOS).crop((212, 260, 812, 860)).save(O / "faces" / f"fullres_{n}_{t.split()[0]}.png")
print("DIAGNOSTIC_OK", len(res))
