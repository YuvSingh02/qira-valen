#!/usr/bin/env python3
"""finish_captions_v2.py CORRECTED.txt [--check]   lines 'ID|caption without trigger'. Captions stay private (never in git). Checks the rules against configs/v2_dataset_final.json,
writes captions/ beside the untouched raw ones, builds dataset/training_v2 (36 png + 36 txt) and verifies hashes, pairing, duplicates, decoding and training buckets. No training."""
import hashlib, json, re, shutil, sys, itertools
from pathlib import Path
C = json.load(open("configs/v2_dataset_final.json")); T = C["trigger"]; X = {x["id"]: x for x in C["images"]}; h = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
L = dict(l.split("|", 1) for l in Path(sys.argv[1]).read_text().splitlines()); assert set(L) == set(X) and len(L) == 36, set(L) ^ set(X)
BAN = r"\b(brunette|dark hair|brown hair|black hair|dark brown|freckle\w*|mole\w*|cheekbone\w*|jaw\w*|nose|skin|(green|hazel|brown) eyes|slim|toned|curvy|hourglass|hips|bust|breast\w*|figure|young|beautiful|age\w*|year\w*|Qira|Z3lv4F05)\b"
STY = dict(wavy="wavy", straight="straight", ponytail="ponytail", bun="bun", wet="wet"); VW = {"front": "front view", "rear": "view from behind", "left 3/4": "three-quarter view", "right 3/4": "three-quarter view", "left profile": "side profile facing left", "right profile": r"side (profile|view) facing right"}
DIR = {"left 3/4": "left", "right 3/4": "right"}; FR = {"full length": "full-body shot", "knees up": r"from the (knees|thighs) up|three-quarter-length", "waist up": "from the (waist|thighs) up", "head and shoulders": "head and shoulders"}
EX = {"neutral": r"neutral|calm|serious|thoughtful", "soft smile": "smile", "laugh": "laugh", "worried": "worried", "surprised": "surprise", "open smile": "open smile", "eyes closed": "eyes closed", "looking up": "looks up", "looking down": "looks down", "not visible": "face not visible"}
CL = {"swimwear": "bikini", "evening": "dress|halter"}; full = {}
for i, c in L.items():
    x = X[i]; c = f"{T} {c.strip()}"; full[i] = c; assert c.count(T) == 1 and c.isascii() and c.endswith(".") and c.count(".") == 1 and "  " not in c, i; b = re.search(BAN, c, re.I); assert not b, (i, b); assert 40 <= len(c.split()) <= 75, (i, len(c.split()))
    for n, r in (("hair", STY[x["hair"]]), ("view", VW[x["view"]]), ("framing", FR[x["framing"]]), ("expression", EX[x["expression"]]), ("light", r"light|sunlight"), ("she", r"\bher\b"), ("clothes", CL.get(x["clothes"], "."))): assert re.search(r, c), (i, n, r)
    if x["view"] in DIR: assert re.search(DIR[x["view"]], c.split(";")[1]), (i, "direction")
    if x["view"] != "rear": assert ("no bangs" in c and "forehead bare" in c) if not x["fringe"] else ("bangs" in c and "no bangs" not in c), (i, "bangs")
    else: assert "bangs" not in c, i
assert len(set(full.values())) == 36; sim = max((len(set(a.split()) & set(b.split())) / len(set(a.split()) | set(b.split())), p, q) for (p, a), (q, b) in itertools.combinations(full.items(), 2)); print("RULES_OK 36 | words", min(len(c.split()) for c in full.values()), "to", max(len(c.split()) for c in full.values()), "| most alike", round(sim[0], 2), sim[1:], "| royal blue", sum("royal blue" in c for c in full.values()), "| grey wall", sum(bool(re.search(r"grey wall", c)) for c in full.values()))
if "--check" in sys.argv: sys.exit()
from PIL import Image
Q = Path("/workspace/qira_v2"); K, V, O = Q / "captioning", Q / "dataset/final_v2", Q / "dataset/training_v2"; assert not O.exists() and not (K / "captions").exists(); (K / "captions").mkdir(); O.mkdir()
raw = {l.split("  ")[1]: l.split("  ")[0] for l in (K / "SHA256SUMS.captions_raw").read_text().splitlines()}; assert len(raw) == 36 and all(h(K / "captions_raw" / n) == s for n, s in raw.items())
img = {l.split("  images/")[1][:-4]: l.split("  ")[0] for l in (V / "SHA256SUMS").read_text().splitlines()}; assert set(img) == set(X); R = []
from collections import Counter
def bucket(w, hh, res, d=16): s = (res * res / (w * hh)) ** .5; return int(w * min(s, 1)) // d * d, int(hh * min(s, 1)) // d * d
B = {r: Counter() for r in (512, 768, 1024)}
for i, s in img.items():
    (K / "captions" / f"{i}.txt").write_text(full[i] + "\n"); shutil.copyfile(V / "images" / f"{i}.png", O / f"{i}.png"); shutil.copyfile(K / "captions" / f"{i}.txt", O / f"{i}.txt"); assert h(O / f"{i}.png") == s == h(V / "images" / f"{i}.png"); im = Image.open(O / f"{i}.png"); im.load(); assert im.mode == "RGB", (i, im.mode); w, hh = im.size; assert min(w, hh) >= 512
    [B[r].update([bucket(w, hh, r)]) for r in B]; R.append(dict(stem=i, size=[w, hh], png_sha256=s, txt_sha256=h(O / f"{i}.txt"), words=len(full[i].split())))
f = sorted(p.name for p in O.iterdir()); assert len(f) == 72 and {x[:-4] for x in f if x.endswith(".png")} == {x[:-4] for x in f if x.endswith(".txt")} == set(X); assert len({r["png_sha256"] for r in R}) == 36 == len({r["txt_sha256"] for r in R})
(K / "SHA256SUMS.captions").write_text("".join(f"{h(p)}  {p.name}\n" for p in sorted((K / "captions").iterdir()))); (O.parent / "training_v2.SHA256SUMS").write_text("".join(f"{h(O / n)}  {n}\n" for n in f)); (K / "TRAINING_MANIFEST.json").write_text(json.dumps(dict(trigger=T, count=36, changed_from_raw=sum((K / "captions" / n).read_text().strip() != (K / "captions_raw" / n).read_text().strip() for n in raw), files=R), indent=1))
print("PAIRS_OK 36 png + 36 txt, all RGB, unique, readable"); [print("bucket", r, dict(c)) for r, c in B.items()]
