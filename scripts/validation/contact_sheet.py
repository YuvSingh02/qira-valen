#!/usr/bin/env python3
"""Full-image and face contact sheets from configs/dataset_status.json, plus 860 px parts (not backed up) for viewing in a browser."""
import json, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path("/workspace/qira-run/dataset"); O = R / "contact_sheet"; V = Path("/workspace/qira-run/sheet_parts"); s = json.load(open("configs/dataset_status.json"))
for d in (O, V): shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
F = ImageFont.load_default(size=19); T = ImageFont.load_default(size=30); crops = json.load(open(R / "batch1/images/manifest.json"))["face_crops"]
def find(g): m = list(R.glob(g)); assert len(m) == 1, (g, m); return m[0]
def face(t):
    f = find(t["file"])
    if "batch1" not in str(f): q = f.parent.parent / "faces" / f.name; return q if q.exists() else None
    if t["label"] in ("BACK-VIEW", "CANYON"): return None
    k = [k for k in crops if t["label"] in k]; assert len(k) == 1, (t["label"], sorted(crops)); return Path(crops[k[0]])
def sheet(name, groups):
    rows = lambda n: -(-n // 4); H = sum(60 + rows(len(g[1])) * 460 for g in groups); X = Image.new("RGB", (1720, H), (15, 15, 15)); D = ImageDraw.Draw(X); y = 0
    for title, items, c in groups:
        D.text((10, y + 12), title, fill=c, font=T); y += 60
        for i, (f, l) in enumerate(items):
            x, yy = (i % 4) * 430, y + (i // 4) * 460; X.paste(Image.open(f).convert("RGB").resize((424, 424), Image.LANCZOS), (x + 3, yy)); D.text((x + 5, yy + 428), l, fill="white", font=F)
        y += rows(len(items)) * 460
    X.save(O / f"{name}.jpg", quality=93); n = 0
    for yy in range(0, H, 860):
        for xx in (0, 860): Z = Image.new("RGB", (860, 860)); Z.paste(X.crop((xx, yy, xx + 860, min(yy + 860, H)))); Z.save(V / f"{name}_{n}.png"); n += 1
    print("SHEET_OK", name, X.size, n, "parts", [len(g[1]) for g in groups])
G, A = (90, 220, 110), (255, 190, 60); p, r = s["pass"], s["review_latest"]
sheet("full_images", [(f"Qira dataset: {len(p)} PASS", [(find(t["file"]), f"{t['label']}  ({t['outfit']})") for t in p], G), (f"Latest batch, held for REVIEW: {len(r)} (not in the dataset)", [(find(t["file"]), t["label"]) for t in r], A)])
sheet("faces", [("C5 master face, then every visible PASS face", [(crops["ORIGINAL"], "C5 MASTER")] + [(face(t), t["label"]) for t in p if face(t)], G), (f"Latest batch, held for REVIEW: {len(r)}", [(face(t), t["label"]) for t in r], A)])
