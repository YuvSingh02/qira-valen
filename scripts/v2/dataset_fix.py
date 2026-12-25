#!/usr/bin/env python3
"""Ten corrections asked for by the owner on 2026-12-26. At most four attempts per image, 9B and 4B counted together. Earlier files are never touched.   dataset_fix.py ROW... (4:ROW = Klein 4B)"""
import json, sys, time
import pilot as T, dataset_gen as G
O = T.Q / "dataset/fix10"; O.mkdir(parents=True, exist_ok=True); FULL = (864, 1536); G.SIZE.update({"003": FULL, "008": FULL, "035": FULL})
G.FACE = " Exactly the same face as the reference: same green-hazel eyes, dark brows, nose, lips and jaw. 25 years old, natural skin texture with fine pores. Realistic smartphone photo, neutral white balance."
A = {1: {
 "003": ("W", "PR", "B", "Full-length photo, head to toe, both bare feet visible: {w} walks along the waterline in right profile, nose pointing right, soft smile.", "Plain emerald green bikini. Beach, golden hour."),
 "008": ("T", "H", "B", "Full-length photo, head to toe, both bare feet visible: {w} stands beside a swimming pool, facing the camera, arms relaxed, calm serious look.", "Plain opaque olive bikini. Late sun, soft light on her face."),
 "011": ("T", "H", "B", "Photo from slightly below: {w} sits on a swimming pool edge at night, hands resting beside her, thoughtful look.", "Plain chocolate brown bikini. Soft white pool lights, natural fair skin tone."),
 "015": ("W", "L", "B", "Photo from head to knees: {w} stands in a gym, head turned three-quarters to the left, talking to someone off camera. Both whole arms visible, one hand gestures, the other hangs relaxed.", "Loose plum tank top, plum leggings. A wall mirror behind her shows only her back."),
 "019": ("S", "PL", "U", "Waist-up side photo of {w}, strict left profile, nose pointing to the left edge, arms loosely crossed, thoughtful look.", "Navy running top, grey joggers. Park, soft golden hour."),
 "035": ("P", "H", "B", "Full-length photo, head to toe, both shoes visible: {w} stands on a city pavement, facing the camera, hands in her jacket pockets, relaxed neutral face.", "Tan jacket, white t-shirt, black jeans, white sneakers. Overcast daylight."),
 "036": ("S", "R", "B", "Photo from head to knees: {w} leans one shoulder on a brick wall in a city street at night, head turned slightly to the right, both eyes visible, serious look.", "Black leather jacket, black t-shirt, dark jeans. Soft white shop window light."),
 "047": ("P", "L", "C", "Head-and-shoulders photo of {w} from behind, looking back over her shoulder, lips parted as she speaks.", "Champagne satin slip dress. Hotel doorway, low sun with natural shadows, true skin colour."),
 "053": ("T", "H", "C", "Close-up portrait from slightly above: {w} rests her head on a white pillow, shy small smile, eyes looking down.", "White bathrobe. Bedroom, window daylight."),
 "057": ("B", "H", "C", "Close-up front portrait of {w}, soft natural smile, hands not visible.", "Grey wool scarf, camel coat. Park, overcast daylight.")}}
# from attempt 2: complete texts of their own, anchored on the approved face picture (empty last field = nothing is added)
A[2] = {
 "011": ("T", "H", "B", "Keep the woman in the first image exactly: same face, same wet slicked-back hair, same figure. She now sits on the edge of a swimming pool at night, hands resting beside her, calm thoughtful look. Plain chocolate brown bikini. Soft white light on her, true skin colour, dark garden behind the pool. Smartphone photo from head to knees.", ""),
 "036": ("S", "H", "B", "Keep the woman in the first image exactly: same face, same long straight dark hair with a middle part, same figure. She now leans one shoulder on a brick wall in a city street at night, calm serious look. Black leather jacket, black t-shirt, dark jeans. Soft neutral light on her face, street lamps and lit windows behind. Smartphone photo from head to knees.", ""),
 "019": ("S", "PL", "U", "The woman in the first image in exactly the same left profile with the same face, now with long straight dark hair, middle part, no bangs. Thoughtful look, arms loosely crossed. Navy running top, grey joggers. Park, soft golden hour light. Waist-up smartphone photo, clear young skin, neutral colours.", ""),
 "053": ("T", "H", "C", "The woman in the first image, exactly the same face and the same wet slicked-back hair, now rests her cheek on a white pillow, shy small smile, eyes looking down. White bathrobe. Close-up smartphone photo from slightly above, soft window daylight, clear young skin, neutral colours.", ""),
 "057": ("B", "H", "C", "Keep the woman in the first image exactly: same face, same messy bun, same gentle smile. She now wears a grey wool scarf and a camel coat in a park. Close-up smartphone photo, soft overcast daylight, clear young natural skin, neutral colours.", ""),
 "047": ("P", "L", "C", "The woman in these images, exactly the same face, dark hair in a high ponytail, seen from behind and looking back over her shoulder, relaxed, lips slightly parted. Champagne satin slip dress, hotel doorway. Head-and-shoulders smartphone photo, soft low sun with natural shadows, clear young skin, neutral true colours.", "")}
_text = G.text; G.text = lambda r, n: G.spec(r, n)[3] if not G.spec(r, n)[4] else _text(r, n)
log = O / "provenance.jsonl"
def past(row): return [r for r in map(json.loads, log.read_text().splitlines()) if r["row"] == f"QV2-{row}"] if log.exists() else []
sys.path.insert(0, "/workspace/acfs/scripts/generation")
for a in sys.argv[1:]:
    m, row = (4, a[2:]) if a.startswith("4:") else (9, a); n = len(past(row)) + 1; assert n <= 4, (row, "four attempts used"); v = next(A[k][row] for k in sorted(A, reverse=True) if k <= n and row in A[k])
    G.spec = lambda r, _n, v=v: v; f = O / f"QV2-{row}_a{n}_{m}b.png"; t = time.time(); s0 = G.seed; G.seed = lambda r, _n, mm: 2640000 + _n * 1000 + int(r); ps, rf = (G.four if m == 4 else G.nine)(row, n, f); G.seed = s0
    rec = dict(id=f.stem, row=f"QV2-{row}", attempt=n, model="FLUX.2 klein 9B FP8" if m == 9 else "FLUX.2 klein 4B", workflow=f"CCC 4.01 pass {ps}" if m == 9 else "direct ComfyUI graph", steps=20 if m == 9 else 4, seed=2640000 + n * 1000 + int(row), prompt=G.text(row, n), inputs={p.name: T.sha(p) for p in rf}, sha256=T.sha(f), seconds=round(time.time() - t, 1), licence="FLUX Non-Commercial v2.1 and PolyForm Noncommercial node (Q-R1, Q-R3)" if m == 9 else "Apache 2.0 model", made=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    with open(log, "a") as g: g.write(json.dumps(rec) + "\n")
    print("MADE", f.stem, rec["seconds"], flush=True)
print("FIX_BATCH_DONE", flush=True)
