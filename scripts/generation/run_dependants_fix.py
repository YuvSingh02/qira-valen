#!/usr/bin/env python3
"""Rerun ONLY the 6 passes that use CLOSE-FRONT, from the exact batch 1 job. Changed: the CLOSE-FRONT prompt wording (#2772) and
STYLE for CLOSE-FRONT only (its text join #2708 gets an empty first string; shared STYLE #547 stays, so the 6 keep theirs)."""
import copy, hashlib, json, shutil, sys, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
R = Path("/workspace/qira-run/dataset"); O = R / "batch1_fix"; C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"; b1 = R / "batch1/images"
SIX = {"2774": "CLOSE-PROFILE", "2771": "CLOSE-ANGRY", "2702": "CLOSE-SAD", "2674": "CLOSE-SMILE", "2701": "PARK-SMOKE", "2657": "BACKLIT"}; ALL = {**SIX, "2651": "CLOSE-FRONT"}
for d in ("images", "faces", "panels"): (O / d).mkdir(parents=True, exist_ok=True)
assert not list((O / "images").glob("*.png")), "already generated"
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); guard = {p.name: sha(p) for p in b1.glob("*.png")}; assert len(guard) == 24
S = json.load(open(R / "batch1/run/prompt_sent_by_editor.json"))["prompt"]
saves = {v["inputs"]["images"][0].split(":")[0]: k for k, v in S.items() if v["class_type"] == "SaveImage"}; saves = {ALL[i]: saves[i] for i in ALL}
keep, todo = set(), list(saves.values())
while todo:
    k = todo.pop()
    if k not in keep: keep.add(k); todo += [x[0] for x in S[k]["inputs"].values() if isinstance(x, list) and len(x) == 2 and str(x[0]) in S]
base = {k: S[k] for k in keep}; p = copy.deepcopy(base); assert sum(v["class_type"] == "SamplerCustomAdvanced" for v in p.values()) == 7
p["2772"]["inputs"]["string"] = next(t for t in json.load(open("configs/closeup_diagnostic.json"))["tests"] if t["id"] == "D4")["set"]["2772"]["string"]; assert p["2708"]["inputs"]["string_1"] == ["547", 0]; p["2708"]["inputs"]["string_1"] = ""
t = time.time(); h = P.run(B, p); assert h["status"]["status_str"] == "success", str(h["status"])[:900]; e = h["prompt"][2]
d = sorted((n, i) for n in e for i in e[n]["inputs"] if e[n]["inputs"][i] != base[n]["inputs"][i]); assert set(e) == set(base) and d == [("2708", "string_1"), ("2772", "string")], d
seeds = {ALL[k.split(":")[0]]: v["inputs"]["noise_seed"] for k, v in e.items() if v["class_type"] == "RandomNoise"}
print("PROOF", len(e), "nodes; changed only", d, "| shared STYLE kept:", e["547"]["inputs"]["string"][:40], flush=True)
info = P.get(B + "/object_info"); res = []
for n, k in saves.items():
    im = h["outputs"][k]["images"][0]; src = C / "output" / im["subfolder"] / im["filename"]
    if n == "CLOSE-FRONT":
        q = np.abs(np.asarray(Image.open(src).convert("RGB")).astype(int) - np.asarray(Image.open(R / "closeup_combo/D3D4.png").convert("RGB"))); print("reference vs approved close-up: max pixel difference", q.max(), flush=True); ref = int(q.max()); continue
    f = O / "images" / f"{n}.png"; shutil.copy(src, f); shutil.copy(f, C / f"input/qira/fix_{n}.png"); g = P.run(B, P.crop_prompt(info, f"qira/fix_{n}.png", f"qira/fix_faces/{n}")); m = g["outputs"]["3"]["images"][0]; shutil.copy(C / "output" / m["subfolder"] / m["filename"], O / "faces" / f"{n}.png")
    res.append({"id": n, "seed": seeds[n], "sha256": sha(f)})
man = json.load(open(b1 / "manifest.json"))["face_crops"]; F = ImageFont.load_default(size=28); fit = lambda q, w: Image.open(q).convert("RGB").resize((w, w), Image.LANCZOS)
for r in res:
    n = r["id"]; X = Image.new("RGB", (1530, 1330), (15, 15, 15)); D = ImageDraw.Draw(X); D.text((8, 6), f"{n}: BEFORE", fill=(255, 210, 0), font=F); D.text((773, 6), "AFTER", fill=(255, 210, 0), font=F)
    X.paste(fit(b1 / f"{n}.png", 760), (0, 42)); X.paste(fit(O / "images" / f"{n}.png", 760), (768, 42))
    for j, q in enumerate((man[n], man["ORIGINAL"], O / "faces" / f"{n}.png")): X.paste(fit(q, 506), (j * 512, 820)); D.text((j * 512 + 8, 826), ("before", "C5 MASTER", "after")[j], fill=(255, 210, 0), font=F)
    X.save(O / "panels" / f"{n}.jpg", quality=93)
assert guard == {p.name: sha(p) for p in b1.glob("*.png")}; json.dump({"results": res, "changes": d, "reference_max_diff": ref, "seconds": round(time.time() - t), "job": e}, open(O / "manifest.json", "w"), indent=1)
(O / "SHA256SUMS").write_text("".join(f"{r['sha256']}  images/{r['id']}.png\n" for r in res)); print("BATCH1_UNCHANGED", len(guard)); print("FIX_OK", len(res), round(time.time() - t), "s")
