#!/usr/bin/env python3
"""F05 collector (imported, unmodified) pointed at Qira's master, then one audit panel per image: image | master face | face crop."""
import hashlib, itertools, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/workspace/acfs/scripts/validation"); import collect_ccc_original as C
C.P.MASTER = Path("/workspace/qira-run/master/master_QIRA_C5_final.png"); C.main()
O = Path(sys.argv[sys.argv.index("--out") + 1]); m = json.load(open(O / "manifest.json")); (O / "panels").mkdir(exist_ok=True); F = ImageFont.load_default(size=30)
def fit(p, w, h):
    t = Image.new("RGB", (w, h), (28, 28, 28))
    if p: i = Image.open(p).convert("RGB"); k = min(w / i.width, h / i.height); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); t.paste(i, ((w - i.width) // 2, (h - i.height) // 2))
    return t
ha, sums = {}, []
for r in m["results"]:
    P = Image.new("RGB", (1024, 1590), (15, 15, 15)); P.paste(fit(r["file"], 1024, 1024), (0, 40)); P.paste(fit(m["face_crops"]["ORIGINAL"], 508, 508), (0, 1074)); P.paste(fit(m["face_crops"][r["id"]], 508, 508), (516, 1074))
    ImageDraw.Draw(P).text((8, 2), f"{r['id']}  seed {r['seed']}   |  below: master face / this face", fill=(255, 210, 0), font=F); P.save(O / "panels" / f"{r['id']}.jpg", quality=92)
    g = np.asarray(Image.open(r["file"]).convert("L").resize((9, 8), Image.LANCZOS)).astype(int); ha[r["id"]] = (g[:, 1:] > g[:, :-1]).ravel(); r["pixel_sha256"] = hashlib.sha256(Image.open(r["file"]).convert("RGB").tobytes()).hexdigest()
    sums.append(f"{hashlib.sha256(Path(r['file']).read_bytes()).hexdigest()}  {Path(r['file']).name}")
near = [(a, b, int((ha[a] != ha[b]).sum())) for a, b in itertools.combinations(ha, 2) if (ha[a] != ha[b]).sum() <= 10]; px = [r["pixel_sha256"] for r in m["results"]]
json.dump({"exact_duplicates": len(px) - len(set(px)), "near_pairs_dhash_le_10": near}, open(O / "duplicates.json", "w"), indent=1); json.dump(m, open(O / "manifest.json", "w"), indent=1); (O / "SHA256SUMS").write_text("\n".join(sums) + "\n")
print("PANELS_OK", len(ha), "exact dup", len(px) - len(set(px)), "near", near)
