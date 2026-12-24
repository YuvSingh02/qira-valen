#!/usr/bin/env python3
"""Copies the selected images byte for byte into dataset/final_v1, writes manifest + SHA256SUMS, makes them read-only. Refuses to overwrite."""
import hashlib, itertools, json, os, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
R = Path("/workspace/qira-run/dataset"); s = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "configs/dataset_status.json")); O = R / s["name"]; I = O / "images"; assert not O.exists(), "already frozen"; I.mkdir(parents=True)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); known = {}
for d in ("soft_set1", "soft_set2", "soft_set3", "soft_set4", "expressions1"): known |= {f"{d}/images/{r['id']}.png": r for r in json.load(open(R / d / "manifest.json"))["results"]}
out, H = [], {}
for t in s["pass"]:
    m = list(R.glob(t["file"])); assert len(m) == 1, (t["file"], m); src = m[0]; rel = str(src.relative_to(R)); h = sha(src); k = known.get(rel); assert k is None or k["sha256"] == h, rel
    dst = I / f"{t['id']}.png"; shutil.copyfile(src, dst); assert sha(dst) == h; im = Image.open(dst); im.load(); assert im.size == (1024, 1024) and im.format == "PNG", (rel, im.size)
    z = np.asarray(im.convert("L").resize((9, 8), 3)).astype(int); H[t["id"]] = (z[:, 1:] > z[:, :-1]).ravel(); os.chmod(dst, 0o444)
    out.append({k2: t[k2] for k2 in ("id", "label", "outfit", "framing", "view", "setting")} | {"source": rel, "seed": k and k["seed"], "sha256": h})
assert len({o["sha256"] for o in out}) == len(out); near = sorted((int((H[a] != H[b]).sum()), a, b) for a, b in itertools.combinations(H, 2))[:6]
(O / "SHA256SUMS").write_text("".join(f"{o['sha256']}  images/{o['id']}.png\n" for o in out)); json.dump({"name": s["name"], "count": len(out), "closest_pairs_of_64": near, "images": out}, open(O / "manifest.json", "w"), indent=1)
for f in ("SHA256SUMS", "manifest.json"): os.chmod(O / f, 0o444)
print("FROZEN", len(out), "| exact duplicates 0 | closest", near[:4], "| SHA256SUMS", sha(O / "SHA256SUMS"))
