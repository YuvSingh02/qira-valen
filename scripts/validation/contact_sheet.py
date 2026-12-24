#!/usr/bin/env python3
"""Consolidated contact sheet from configs/dataset_status.json, plus 860 px parts for viewing in a browser."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path("/workspace/qira-run/dataset"); O = R / "contact_sheet"; O.mkdir(exist_ok=True); s = json.load(open("configs/dataset_status.json")); F = ImageFont.load_default(size=19); T = ImageFont.load_default(size=30)
def find(g): m = list(R.glob(g)); assert len(m) == 1, (g, m); return m[0]
rows = lambda n: -(-n // 4); H = 60 + rows(len(s["pass"])) * 460 + 60 + rows(len(s["review_set2"])) * 460; X = Image.new("RGB", (1720, H), (15, 15, 15)); D = ImageDraw.Draw(X); y = 0
for title, items, c in ((f"Qira dataset: {len(s['pass'])} PASS", s["pass"], (90, 220, 110)), (f"New images held for REVIEW: {len(s['review_set2'])} (not in the dataset)", s["review_set2"], (255, 190, 60))):
    D.text((10, y + 12), title, fill=c, font=T); y += 60
    for i, t in enumerate(items):
        x, yy = (i % 4) * 430, y + (i // 4) * 460; X.paste(Image.open(find(t["file"])).convert("RGB").resize((424, 424), Image.LANCZOS), (x + 3, yy)); D.text((x + 5, yy + 428), t["label"] + (f"  ({t['outfit']})" if "outfit" in t else ""), fill="white", font=F)
    y += rows(len(items)) * 460
X.save(O / "contact_sheet.jpg", quality=93); n = 0
for yy in range(0, H, 860):
    for xx in (0, 860): Z = Image.new("RGB", (860, 860)); Z.paste(X.crop((xx, yy, xx + 860, min(yy + 860, H)))); Z.save(O / f"part{n}.png"); n += 1
print("SHEET_OK", X.size, n, "parts")
