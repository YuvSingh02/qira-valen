#!/usr/bin/env python3
"""8 CLOSE-FRONT candidates. Source: the exact job the editor sent for batch 1, reduced to the CLOSE-FRONT SaveImage and its
ancestors. Every node is asserted identical to the sent job except the RandomNoise seed. Batch 1 files are only read."""
import copy, hashlib, json, shutil, sys, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
B = "http://127.0.0.1:8388"; C = Path("/workspace/acfs-env/ComfyUI"); R = Path("/workspace/qira-run"); O = R / "dataset/closefront_seeds"; b1 = R / "dataset/batch1"
MASTER = R / "master/master_QIRA_C5_final.png"; SEEDS = list(range(2612701, 2612709)); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for d in ("images", "faces", "panels"): (O / d).mkdir(parents=True, exist_ok=True)
guard = {p.name: sha(p) for p in (b1 / "images").glob("*.png")}
assert sha(MASTER) == sha(C / "input/master_QIRA_C5.png")
sent = json.load(open(b1 / "run/prompt_sent_by_editor.json"))["prompt"]
save = [k for k, v in sent.items() if v["class_type"] == "SaveImage" and v["inputs"]["images"][0].split(":")[0] == "2651"]; assert len(save) == 1, save
keep, todo = set(), [save[0]]
while todo:
    k = todo.pop()
    if k in keep: continue
    keep.add(k); todo += [x[0] for x in sent[k]["inputs"].values() if isinstance(x, list) and len(x) == 2 and str(x[0]) in sent]
sub = {k: sent[k] for k in keep}; noise = [k for k, v in sub.items() if v["class_type"] == "RandomNoise"]; assert len(noise) == 1 and sub[noise[0]]["inputs"]["noise_seed"] == 2608003
assert sum(v["class_type"] == "SamplerCustomAdvanced" for v in sub.values()) == 1
print("nodes", len(sub), "seed node", noise[0], "| only the seed differs from the batch 1 job", flush=True)
info = P.get(B + "/object_info")
def crop(src, key):
    n = f"cf_{key}.png"; shutil.copy(src, C / "input/qira" / n); h = P.run(B, P.crop_prompt(info, f"qira/{n}", f"qira/cf_faces/{key}")); im = h["outputs"]["3"]["images"][0]
    shutil.copy(C / "output" / im["subfolder"] / im["filename"], O / "faces" / f"{key}.png"); return O / "faces" / f"{key}.png"
F = ImageFont.load_default(size=34); fit = lambda p, w: Image.open(p).convert("RGB").resize((w, w), Image.LANCZOS)
mf = crop(MASTER, "MASTER"); old = crop(b1 / "images/CLOSE-FRONT.png", "BATCH1"); res = []
for n, s in enumerate(SEEDS, 1):
    p = copy.deepcopy(sub); p[noise[0]]["inputs"]["noise_seed"] = s
    d = [(k, i) for k in p for i in p[k]["inputs"] if p[k]["inputs"][i] != sent[k]["inputs"][i]]; assert d == [(noise[0], "noise_seed")], d
    t = time.time(); h = P.run(B, p); assert h["status"]["status_str"] == "success", str(h["status"])[:1000]
    im = h["outputs"][save[0]]["images"][0]; f = O / "images" / f"CF{n}_s{s}.png"; shutil.copy(C / "output" / im["subfolder"] / im["filename"], f); fc = crop(f, f"CF{n}")
    res.append({"n": n, "seed": s, "file": f.name, "sha256": sha(f), "seconds": round(time.time() - t, 1)}); print(res[-1], flush=True)
    S = Image.new("RGB", (1208, 1900), (15, 15, 15)); D = ImageDraw.Draw(S); D.text((8, 4), f"{n}   seed {s}   |   top: master / candidate    bottom: candidate, full frame", fill=(255, 210, 0), font=F)
    S.paste(fit(mf, 600), (0, 50)); S.paste(fit(fc, 600), (608, 50)); S.paste(fit(f, 1208), (0, 658)); S.save(O / "panels" / f"CF{n}.jpg", quality=93)
T = [("MASTER", mf), ("batch 1 (old seed)", old)] + [(f"{r['n']}   seed {r['seed']}", O / "faces" / f"CF{r['n']}.png") for r in res]
S = Image.new("RGB", (5 * 480, 2 * 524), (15, 15, 15)); D = ImageDraw.Draw(S)
for k, (t, p) in enumerate(T): x, y = k % 5 * 480, k // 5 * 524; D.text((x + 8, y + 4), t, fill=(255, 210, 0), font=F); S.paste(fit(p, 476), (x, y + 46))
S.save(O / "comparison_faces.jpg", quality=93)
json.dump({"pass": "CLOSE-FRONT (#2651)", "seed_node": noise[0], "nodes": len(sub), "old_seed": 2608003, "candidates": res}, open(O / "manifest.json", "w"), indent=1)
assert guard == {p.name: sha(p) for p in (b1 / "images").glob("*.png")}; print("BATCH1_UNCHANGED", len(guard)); print("CLOSEFRONT_SEEDS_OK", len(res))
