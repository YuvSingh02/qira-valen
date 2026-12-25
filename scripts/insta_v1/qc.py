#!/usr/bin/env python3
"""QC verdicts for the 67 photos (one reviewer, Claude, by eye at 640 px panels plus face crops).
qc.py write -> docs/audit/insta_v1_qc.json | qc.py place -> QC_REPORT.md in every carousel folder on the box + checksums
READY = postable as it is; REVIEW = usable, owner should look first; REJECT = do not post."""
import hashlib, json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; c = json.load(open(R / "configs/insta_v1.json")); J = R / "docs/audit/insta_v1_qc.json"
N = {  # id: (verdict, failed criteria, note)
"P01_05": ("REVIEW", "text", "Small garbled lettering on the lifeguard tower"), "P01_07": ("REVIEW", "background", "Lifeguard tower stands in the sea; hair damp rather than wet"), "P01_04": ("READY", "", "One foot cut by the left edge"), "P01_01": ("READY", "skin", "Freckles stronger than C5"),
"P02_02": ("READY", "pose", "Stiff stance, feet together"), "P02_03": ("READY", "age", "Smile lines make her look a little over 30"), "P02_04": ("READY", "", "Window reflection is blurred but plausible"), "P02_06": ("REVIEW", "text, expression", "Small garbled street sign; closed smile instead of the toothy one; front foot cut"),
"P03_01": ("READY", "continuity", "Plain cream carpet and different earrings from 02-05"), "P03_02": ("REVIEW", "logo, pose", "Phone-brand logo visible; raised foot behind her looks detached at first glance"), "P03_03": ("REJECT", "clothing", "Ankle strap is loose and not attached to the shoe"), "P03_05": ("READY", "expression", "Looks aside, not at the camera"),
"P04_04": ("READY", "", "Water is at her hips, not her waist"), "P04_05": ("REJECT", "clothing, water", "Water edge runs unnaturally over her chest, bikini looks melted and is a different design"), "P04_06": ("READY", "continuity", "Hair only damp, not soaked"), "P04_07": ("REVIEW", "framing, continuity", "Legs cut off; pool has another shape"),
"P05_01": ("READY", "hair", "Loose hair, not the ponytail; same in 03, 04, 06"), "P05_03": ("READY", "hair", "Loose hair, not the ponytail"), "P05_04": ("READY", "hair, age", "Loose hair; eye lines look over 30"), "P05_06": ("READY", "hair", "Loose hair, front foot cut"), "P05_02": ("REVIEW", "continuity", "The only photo with the requested ponytail, so it does not match the others"), "P05_05": ("REVIEW", "continuity, brief", "Hair half up; no perspiration; reads as a selfie"),
"P06_01": ("READY", "skin", "Freckles stronger than C5"), "P06_02": ("READY", "", "Pinker sand and sky than the others"), "P06_03": ("READY", "skin", "Freckles stronger than C5; front foot cut"), "P06_04": ("REJECT", "framing", "Close rear view cut at the thighs instead of the wide full-figure view"), "P06_05": ("READY", "continuity", "Bikini top is cut slightly differently"),
"P07_01": ("REJECT", "accessories", "Two pairs of sunglasses: on her face and on her head"), "P07_03": ("REVIEW", "accessories", "An extra black bag appears at the lower edge; earrings missing"), "P07_04": ("REVIEW", "text", "Readable invented letters on a shop sign; earrings missing"), "P07_02": ("READY", "", "Tiny unreadable taxi lettering"),
"P08_01": ("REVIEW", "outfit", "Wrap neckline; the other photos show a straight scoop neckline"), "P08_02": ("REVIEW", "text", "Invented restaurant name on a plaque and awning"), "P08_03": ("READY", "continuity", "Window at the upper left looks like daylight"), "P08_04": ("REJECT", "outfit", "Hand wears a beige sweater and jeans show below, not the red dress"), "P08_05": ("READY", "expression", "Soft smile instead of a grin"),
"P09_01": ("READY", "pose", "Both arms reach to the camera"), "P09_03": ("READY", "accessories", "Small ring not in the plan"), "P09_04": ("READY", "", "Faint marks on the book spine; feet cut"),
"P10_05": ("READY", "pose", "Seen from the front with her head in profile, not from behind"), "P10_07": ("READY", "face", "Face is soft at this distance"),
"P11_02": ("READY", "framing", "Toes touch the lower edge"), "P11_03": ("REVIEW", "clothing", "Small dark object on the side of the dress"), "P11_04": ("REVIEW", "anatomy, background", "Leg position under the dress unclear; crowd is sharp, not blurred"), "P11_05": ("READY", "accessories", "Bag shape differs from 02")}
Q = [dict(id=x["id"], post=x["post"], slug=x["slug"], shot=x["shot"], strength=x["strength"], seed=x["seed"], **dict(zip(("verdict", "flags", "note"), N.get(x["id"], ("READY", "", "No fault seen"))))) for x in c["images"]]; cnt = lambda q: {v: sum(x["verdict"] == v for x in q) for v in ("READY", "REVIEW", "REJECT")}
if sys.argv[1] == "write":
    J.write_text(json.dumps(dict(totals=cnt(Q), images=Q), indent=1)); print(cnt(Q)); [print(p["slug"], cnt([x for x in Q if x["post"] == n])) for n, p in enumerate(c["posts"], 1)]; sys.exit()
B = Path("/workspace/insta_v1/instagram_collection_v1"); allsha = []
for n, p in enumerate(c["posts"], 1):
    q = [x for x in Q if x["post"] == n]; t = cnt(q); D = B / p["slug"]
    (D / "QC_REPORT.md").write_text(f"# {p['title']}: {t['READY']} ready, {t['REVIEW']} review, {t['REJECT']} reject\n\nOne reviewer's visual judgement (Claude).\n\n| Photo | Verdict | Flags | Note |\n|---|---|---|---|\n" + "".join(f"| {x['shot']:02d} | {x['verdict']} | {x['flags'] or '-'} | {x['note']} |\n" for x in q))
    allsha += [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {p['slug']}/{f.relative_to(D)}\n" for f in sorted(D.rglob("*")) if f.suffix in (".png", ".jpg") and f.parent.name in ("png", "jpg")]
(B / "images.sha256").write_text("".join(allsha)); print("QC_PLACED", len(allsha), cnt(Q))
