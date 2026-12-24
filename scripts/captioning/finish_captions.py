#!/usr/bin/env python3
"""finish_captions.py CORRECTED.txt : line n = corrected caption of qira_nn without the trigger. Captions stay private (never in git).
Writes captions/ next to the untouched captions_raw/, checks the preset rules, builds the training pairs and verifies every hash."""
import hashlib, json, re, shutil, sys
from pathlib import Path
K = Path("/workspace/qira-run/captioning"); D = Path("/workspace/qira-run/dataset"); V = D / "final_v2"; O = D / "training_v2"; T = "Q1r4V4l3n"; h = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
L = Path(sys.argv[1]).read_text().splitlines(); assert len(L) == 36 and not O.exists() and not (K / "captions").exists()
BAN = r"\b(hair\w*|curl\w*|wavy|waves|bangs|fringe|brunette|freckle\w*|mole\w*|cheekbone\w*|jaw\w*|skin|green eyes|hazel|slim|curvy|hips|young|age\w*|Z3lv4F05)\b"; EXP = r"smil|laugh|neutral|calm|sad|annoyed|wink|thoughtful|relaxed|peaceful|confident"
VIEW = r"front view|side profile|side view|view from behind|three-quarter|three-quarters|profile|over her shoulder|waist-up view|full-body shot|medium shot"; FRAME = r"full-body|close-up|waist-up|medium|from the thighs up|from the chest up|with her knees drawn up"; LIGHT = r"light|sun|overcast|sky"
(K / "captions").mkdir(); seen = set()
for i, x in enumerate(L, 1):
    c = f"{T} {x.strip()}"; w = f"qira_{i:02d}"; assert c.count(T) == 1 and c.isascii() and c.endswith(".") and c.count(".") <= 2, w; b = re.search(BAN, c, re.I); assert not b, (w, b)
    assert re.search(EXP, c) or i in (2, 6), (w, "expression"); assert re.search(VIEW, c) and re.search(FRAME, c) and re.search(LIGHT, c), (w, "view/framing/light"); assert re.search(r"\b(she|her)\b", c), w; assert c not in seen; seen.add(c)
    (K / "captions" / f"{w}.txt").write_text(c + "\n")
raw = {l.split("  ")[1]: l.split("  ")[0] for l in (K / "SHA256SUMS.captions_raw").read_text().splitlines()}; assert len(raw) == 36 and all(h(K / "captions_raw" / n) == s for n, s in raw.items())
(K / "SHA256SUMS.captions").write_text("".join(f"{h(p)}  {p.name}\n" for p in sorted((K / "captions").iterdir()))); img = {l.split("  images/")[1]: l.split("  ")[0] for l in (V / "SHA256SUMS").read_text().splitlines()}
O.mkdir(); rows = []
for n, s in img.items():
    t = n[:-4] + ".txt"; shutil.copyfile(V / "images" / n, O / n); shutil.copyfile(K / "captions" / t, O / t); assert h(O / n) == s == h(V / "images" / n) and h(O / t) == h(K / "captions" / t); rows.append({"stem": n[:-4], "png_sha256": s, "txt_sha256": h(O / t)})
f = sorted(p.name for p in O.iterdir()); assert len(f) == 72 and {x[:-4] for x in f if x.endswith("png")} == {x[:-4] for x in f if x.endswith("txt")}
json.dump({"trigger": T, "count": 36, "changed_from_raw": sum((K / "captions" / n).read_text().strip() != (K / "captions_raw" / n).read_text().strip() for n in raw), "files": rows}, open(K / "TRAINING_MANIFEST.json", "w"), indent=1)
print("PAIRS_OK 36 | raw captions untouched | sha of manifest", h(K / "TRAINING_MANIFEST.json")[:16])
