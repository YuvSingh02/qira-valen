#!/usr/bin/env python3
"""Six soft-light images. Base: the exact batch 1 job, reduced to CLOSE-FRONT and its 6 dependants. Changed: the 7 prompt texts and
STYLE (#547) to empty. Wiring, seeds, models, LoRA, sampler and sizes stay. Batch 1 (with the 7 PASS images) is only read."""
import copy, hashlib, itertools, json, shutil, sys, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
R = Path("/workspace/qira-run/dataset"); O = R / "soft_set1"; C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"; b1 = R / "batch1/images"; cfg = json.load(open("configs/soft_set1.json"))
for d in ("images", "faces", "panels"): (O / d).mkdir(parents=True, exist_ok=True)
assert not list((O / "images").glob("*.png")), "already generated"
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); guard = {p.name: sha(p) for p in b1.glob("*.png")}; assert len(guard) == 24
S = json.load(open(R / "batch1/run/prompt_sent_by_editor.json"))["prompt"]; name = {s["pass"]: s["id"] for s in cfg["shots"]}; name["2651"] = "REF"
saves = {v["inputs"]["images"][0].split(":")[0]: k for k, v in S.items() if v["class_type"] == "SaveImage"}; saves = {i: saves[i] for i in name}
keep, todo = set(), list(saves.values())
while todo:
    k = todo.pop()
    if k not in keep: keep.add(k); todo += [x[0] for x in S[k]["inputs"].values() if isinstance(x, list) and len(x) == 2 and str(x[0]) in S]
base = {k: S[k] for k in keep}; p = copy.deepcopy(base); want = {("547", "string")}
def text_node(i):                                        # pass -> CLIPTextEncode -> join -> its own prompt node
    j = base[f"{i}:648"]["inputs"]["text"][0] if f"{i}:648" in base else next(v["inputs"]["text"][0] for k, v in base.items() if k.startswith(i + ":") and v["class_type"] == "CLIPTextEncode")
    src = [v[0] for a, v in base[j]["inputs"].items() if a.startswith("string_") and isinstance(v, list) and v[0] not in ("547", "549")]; assert len(src) == 1, (i, src); return src[0]
p["547"]["inputs"]["string"] = cfg["style"]; new = {s["pass"]: s["prompt"] for s in cfg["shots"]}; new["2651"] = next(t for t in json.load(open("configs/closeup_diagnostic.json"))["tests"] if t["id"] == "D4")["set"]["2772"]["string"]
for i, t in new.items(): n = text_node(i); assert "string" in p[n]["inputs"], (n, p[n]); p[n]["inputs"]["string"] = t; want.add((n, "string"))
assert len(want) == 8; t0 = time.time(); h = P.run(B, p); assert h["status"]["status_str"] == "success", str(h["status"])[:900]; e = h["prompt"][2]
d = {(n, i) for n in e for i in e[n]["inputs"] if e[n]["inputs"][i] != base[n]["inputs"][i]}; assert set(e) == set(base) and d == want, d ^ want
print("PROOF", len(e), "nodes; changed: STYLE + 7 prompt texts only", sorted(x[0] for x in d), round(time.time() - t0), "s", flush=True)
info = P.get(B + "/object_info"); res = []; ha = {}
for i, k in saves.items():
    im = h["outputs"][k]["images"][0]; src = C / "output" / im["subfolder"] / im["filename"]; n = name[i]
    if n == "REF": q = np.abs(np.asarray(Image.open(src).convert("RGB")).astype(int) - np.asarray(Image.open(R / "closeup_combo/D3D4.png").convert("RGB"))); print("reference vs approved close-up: max pixel difference", q.max(), flush=True); continue
    f = O / "images" / f"{n}.png"; shutil.copy(src, f); shutil.copy(f, C / f"input/qira/soft_{n}.png"); g = P.run(B, P.crop_prompt(info, f"qira/soft_{n}.png", f"qira/soft_faces/{n}")); m = g["outputs"]["3"]["images"][0]; shutil.copy(C / "output" / m["subfolder"] / m["filename"], O / "faces" / f"{n}.png")
    z = np.asarray(Image.open(f).convert("L").resize((9, 8), 3)).astype(int); ha[n] = (z[:, 1:] > z[:, :-1]).ravel(); res.append({"id": n, "pass": i, "seed": next(v["inputs"]["noise_seed"] for a, v in e.items() if a.startswith(i + ":") and v["class_type"] == "RandomNoise"), "sha256": sha(f)})
mf = json.load(open(b1 / "manifest.json"))["face_crops"]["ORIGINAL"]; F = ImageFont.load_default(size=30); fit = lambda q, w: Image.open(q).convert("RGB").resize((w, w), Image.LANCZOS)
for r in res:
    n = r["id"]; X = Image.new("RGB", (1536, 1068), (15, 15, 15)); D = ImageDraw.Draw(X); D.text((8, 4), f"{n}   seed {r['seed']}   |   right: C5 master face, this face", fill=(255, 210, 0), font=F); X.paste(fit(O / "images" / f"{n}.png", 1024), (0, 44)); X.paste(fit(mf, 508), (1028, 44)); X.paste(fit(O / "faces" / f"{n}.png", 508), (1028, 558)); X.save(O / "panels" / f"{n}.jpg", quality=93)
near = [(a, b, int((ha[a] != ha[b]).sum())) for a, b in itertools.combinations(ha, 2) if (ha[a] != ha[b]).sum() <= 8]
assert guard == {p.name: sha(p) for p in b1.glob("*.png")}; json.dump({"config": cfg, "results": res, "near_pairs": near, "job": e}, open(O / "manifest.json", "w"), indent=1); (O / "SHA256SUMS").write_text("".join(f"{r['sha256']}  images/{r['id']}.png\n" for r in res))
print("BATCH1_UNCHANGED", len(guard), "| near pairs", near); print("SOFT_OK", len(res))
