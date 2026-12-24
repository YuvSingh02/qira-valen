#!/usr/bin/env python3
"""Final master = approved C5 with two local pixel repairs (leftover dark fabric beside the hands). Nothing is regenerated.
Also saves the klein-free twin: the geometric C5/B5 reference (Krea 2 pixels, warp and shading only)."""
import hashlib, json, shutil
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
R = Path("/workspace/qira-run"); O = R / "master"; O.mkdir(exist_ok=True); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
C5 = R / "body_edit_round2/final/Q05_C5_moderate.png"; Q = R / "provisional_master/Q05_s2612291.png"; TW = R / "body_edit_round2/ref/C5_reference.png"
assert sha(C5) == "bf5dd405420e13a0b88d56c09eb1902c61c9011e3ec71b59e6a5258422876643" and sha(Q) == json.load(open("configs/provisional_master.json"))["sha256"]
c = np.asarray(Image.open(C5).convert("RGB")).astype(float); q = np.asarray(Image.open(Q).convert("RGB")).astype(int); out = c.copy(); H, W = c.shape[:2]
# 1 left of image: refill the patch from the clean fabric to its right, slightly darker towards the thigh edge
ys = np.arange(H); edge = np.interp(ys, [1331, 1350, 1372, 1385, 1402, 1424, 1439], [273.4, 275.2, 279.6, 282.2, 285.2, 291.8, 297.4]); X = np.arange(W)[None, :]
d = X - edge[:, None]; m = np.clip(d + .5, 0, 1) * np.clip((36 - d) / 8, 0, 1) * np.clip((ys - 1296) / 36, 0, 1)[:, None]; m[:1296] = 0
low = np.stack([gaussian_filter(c[..., k], 4) for k in range(3)], -1); tex = np.roll(c, -44, 1) - np.roll(low, -44, 1)
base = np.roll(low, -44, 1) * (.80 + .20 * np.clip(d / 30, 0, 1))[..., None]; out = out * (1 - m[..., None]) + (base + tex) * m[..., None]
# 2 right of image: navy sliver between thumb and fingers becomes shadowed sage
b = np.zeros((H, W), bool); b[1340:1410, 800:824] = True; L = c.mean(-1); s = b & (c[..., 2] > c[..., 0] + 2) & (L < 95)
a = gaussian_filter(s.astype(float), .8)[..., None] * b[..., None]; out = out * (1 - a) + (L[..., None] * np.array([.95, 1.05, 1.0])) * a
f = np.clip(np.rint(out), 0, 255).astype(np.uint8); ch = np.abs(f.astype(int) - c).max(-1) > 0
F = O / "master_QIRA_C5_final.png"; Image.fromarray(f).save(F); T = O / "master_QIRA_C5_twin_krea_only.png"; shutil.copy(TW, T)
g = np.asarray(Image.open(F)).astype(int); t = np.asarray(Image.open(T).convert("RGB")).astype(int); yy, xx = np.where(ch)
rep = {"master": F.name, "sha256": sha(F), "from": {"C5": sha(C5), "Q05": sha(Q)}, "head_hair_rows_0_679_max_diff_vs_Q05": int(np.abs(g[:680] - q[:680]).max()),
       "pixels_changed_vs_C5": int(ch.sum()), "changed_box_y": [int(yy.min()), int(yy.max())], "sliver_pixels": int(s.sum()),
       "klein_free_twin": {"file": T.name, "sha256": sha(T), "head_hair_max_diff_vs_Q05": int(np.abs(t[:680] - q[:680]).max()), "how": "Q05 (Krea 2) + geometric warp and shading only; same C5 proportions; original outfit"}}
json.dump(rep, open(O / "master.json", "w"), indent=1); (O / "SHA256SUMS").write_text(f"{sha(F)}  {F.name}\n{sha(T)}  {T.name}\n")
shutil.copy(F, "/workspace/acfs-env/ComfyUI/input/master_QIRA_C5.png"); print(json.dumps(rep)); print("MASTER_OK" if rep["head_hair_rows_0_679_max_diff_vs_Q05"] == 0 else "MASTER_FAIL")
