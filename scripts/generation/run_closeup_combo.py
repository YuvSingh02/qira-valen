#!/usr/bin/env python3
"""One approved image: D4 wording + D3 empty STYLE. Everything else is the batch 1 CLOSE-FRONT job, proven from the server's record."""
import copy, hashlib, json, shutil, sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, "/workspace/acfs/scripts/generation"); import run_ccc_pilot as P
R = Path("/workspace/qira-run/dataset"); O = R / "closeup_combo"; O.mkdir(exist_ok=True); C = Path("/workspace/acfs-env/ComfyUI"); B = "http://127.0.0.1:8388"
S = json.load(open(R / "batch1/run/prompt_sent_by_editor.json"))["prompt"]; T = {t["id"]: t["set"] for t in json.load(open("configs/closeup_diagnostic.json"))["tests"]}
assert not (O / "D3D4.png").exists(), "already generated"
save = next(k for k, v in S.items() if v["class_type"] == "SaveImage" and v["inputs"]["images"][0].split(":")[0] == "2651"); keep, todo = set(), [save]
while todo:
    k = todo.pop()
    if k not in keep: keep.add(k); todo += [x[0] for x in S[k]["inputs"].values() if isinstance(x, list) and len(x) == 2 and str(x[0]) in S]
base = {k: S[k] for k in keep}; p = copy.deepcopy(base)
for t in ("D3", "D4"):
    for n, kv in T[t].items(): p[n]["inputs"].update(kv)
h = P.run(B, p); assert h["status"]["status_str"] == "success"; e = h["prompt"][2]
d = sorted((n, i) for n in e for i in e[n]["inputs"] if e[n]["inputs"][i] != base[n]["inputs"][i]); assert set(e) == set(base) and d == [("2772", "string"), ("547", "string")], d
print("PROOF changed only", d, "| STYLE =", repr(e["547"]["inputs"]["string"]), "| seed", e["2651:616"]["inputs"]["noise_seed"])
im = h["outputs"][save]["images"][0]; f = O / "D3D4.png"; shutil.copy(C / "output" / im["subfolder"] / im["filename"], f); shutil.copy(f, C / "input/qira/combo.png")
h = P.run(B, P.crop_prompt(P.get(B + "/object_info"), "qira/combo.png", "qira/combo_face")); im = h["outputs"]["3"]["images"][0]; shutil.copy(C / "output" / im["subfolder"] / im["filename"], O / "D3D4_face.png")
import numpy as np; from scipy.ndimage import gaussian_filter as g
z = np.asarray(Image.open(O / "D3D4_face.png").convert("L").resize((512, 512), 3)).astype(float); m = [round(float((g(z, 1.5) - g(z, 7))[y:y + 70, x:x + 70].std()), 1) for x, y in ((150, 280), (300, 280))]
json.dump({"changes": d, "sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "cheek_mottling": m, "job": e}, open(O / "manifest.json", "w"), indent=1); print("mottling", m, "| D4 3.6/5.2, master 4.4/5.5"); print("COMBO_OK")
