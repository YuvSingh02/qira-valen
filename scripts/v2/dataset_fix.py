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
 "003": ("W", "PR", "B", "The woman in the first image with exactly her figure: full bust, narrow waist, very wide rounded hips, full thighs. She walks barefoot along the waterline of a beach in right profile, nose pointing right, soft smile, loose wavy dark hair with curtain bangs. Plain emerald green bikini. Full-length smartphone photo, head to toe, both feet visible, warm low sun, natural skin colour.", ""),
 "011": ("T", "H", "B", "Keep the woman in the first image exactly: same face, same wet slicked-back hair, same figure. She now sits on the edge of a swimming pool at night, hands resting beside her, calm thoughtful look. Plain chocolate brown bikini. Soft white light on her, true skin colour, dark garden behind the pool. Smartphone photo from head to knees.", ""),
 "036": ("S", "H", "B", "Keep the woman in the first image exactly: same face, same long straight dark hair with a middle part, same figure. She now leans one shoulder on a brick wall in a city street at night, calm serious look. Black leather jacket, black t-shirt, dark jeans. Soft neutral light on her face, street lamps and lit windows behind. Smartphone photo from head to knees.", ""),
 "019": ("S", "PL", "U", "The woman in the first image in exactly the same left profile with the same face, now with long straight dark hair, middle part, no bangs. Thoughtful look, arms loosely crossed. Navy running top, grey joggers. Park, soft golden hour light. Waist-up smartphone photo, clear young skin, neutral colours.", ""),
 "053": ("T", "H", "C", "The woman in the first image, exactly the same face and the same wet slicked-back hair, now rests her cheek on a white pillow, shy small smile, eyes looking down. White bathrobe. Close-up smartphone photo from slightly above, soft window daylight, clear young skin, neutral colours.", ""),
 "057": ("B", "H", "C", "Keep the woman in the first image exactly: same face, same messy bun, same gentle smile. She now wears a grey wool scarf and a camel coat in a park. Close-up smartphone photo, soft overcast daylight, clear young natural skin, neutral colours.", ""),
 "047": ("P", "L", "C", "The woman in these images, exactly the same face, dark hair in a high ponytail, seen from behind and looking back over her shoulder, relaxed, lips slightly parted. Champagne satin slip dress, hotel doorway. Head-and-shoulders smartphone photo, soft low sun with natural shadows, clear young skin, neutral true colours.", "")}
def raw4(row, n, f):
    import body3 as b
    k = G.spec(row, n)[2]; body, head, slot = G.inputs(row, n); r = ([body] if k == "B" else []) + [head] + ([slot] if slot != head else []); W, Hh = G.SIZE.get(row) or (G.TALL if k == "B" else G.PORT); b.gen(f, G.text(row, n), r, G.seed(row, n, 4), w=W, h=Hh); return "direct", r
_four = G.four; G.four = lambda r, n, f: _four(r, n, f) if G.spec(r, n)[4] else raw4(r, n, f)
_text = G.text; G.text = lambda r, n: G.spec(r, n)[3] if not G.spec(r, n)[4] else _text(r, n)
log = O / "provenance.jsonl"
def past(row): return [r for r in map(json.loads, log.read_text().splitlines()) if r["row"] == f"QV2-{row}"] if log.exists() else []
A[4] = {
 "011": ("T", "H", "B", "Keep the woman in the first image exactly: same face, same wet slicked-back hair, same full figure with wide hips. She now sits on the stone edge of a swimming pool at night, hands resting beside her, legs in front, calm thoughtful look. Plain chocolate brown bikini in the same cut. Soft white light, true fair skin colour, dark garden behind the pool. Smartphone photo from head to knees.", ""),
 "036": ("S", "H", "B", "Keep the woman in the first image exactly: same face, same long straight dark hair with a middle part. She now leans one shoulder on a brick wall in a city street at night, calm serious look, head turned slightly to the right. Black leather jacket, black t-shirt, dark jeans. Soft shop window light on her face, natural skin texture, lit street behind. Smartphone photo from head to knees.", "")}
A[3] = {
 "047": ("P", "L", "C", "The woman in the first image, exactly the same face and the same high ponytail with a bare forehead, turned to a three-quarter view as in the second image. Seen from behind, she looks back over her shoulder, relaxed, lips slightly parted. Champagne satin slip dress, hotel doorway. Head-and-shoulders smartphone photo, soft low sun with natural shadows, natural skin texture, neutral true colours.", "")}
HEAD = "Same photo as the first image: same head position, same hair, same light, same background, same camera distance. Only her face changes: it is exactly the face of the woman in the second image, 25 years old. {x} Sharp smartphone photo, natural skin texture, neutral true skin colour."
def head_pass(base, box, slots, extra, seed, out):
    """draws the head region anew at higher resolution with 4B from the approved references, then puts it back with a soft edge; everything outside the box stays pixel-identical"""
    import numpy as np, body3 as b
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    im = Image.open(base).convert("RGB"); x0, y0, x1, y1 = box; c = O / "tmp"; c.mkdir(exist_ok=True); g = c / f"{out.stem}_crop.png"; im.crop(box).resize((1024, 1280), Image.LANCZOS).save(g); t = extra if extra.startswith("Same photo") else HEAD.format(x=extra)
    b.gen(c / f"{out.stem}_head.png", t, [g, *slots], seed, w=1024, h=1280); a = np.asarray(im).astype(float); n = np.asarray(Image.open(c / f"{out.stem}_head.png").convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(float)
    q = max(8, (x1 - x0) // 9); m = np.zeros(a.shape[:2]); m[y0 + q:y1 - q, x0 + q:x1 - q] = 1; m = gaussian_filter(m, q / 2.6); m[:y0] = 0; m[y1:] = 0; m[:, :x0] = 0; m[:, x1:] = 0; r = a.copy(); r[y0:y1, x0:x1] = n; Image.fromarray(np.clip(np.rint(a * (1 - m[..., None]) + r * m[..., None]), 0, 255).astype(np.uint8)).save(out); return t, [g, *slots]
sys.path.insert(0, "/workspace/acfs/scripts/generation")
for a in sys.argv[1:]:
    if a.startswith("H:"):                 # H:ROW:BASEFILE:x0,y0,x1,y1:HAIR[+ANGLE][:extra words]
        _, row, base, box, sl, *ex = a.split(":"); n = len(past(row)) + 1; assert n <= 4, (row, "four attempts used"); f = O / f"QV2-{row}_a{n}_4bh.png"; t = time.time(); bp = T.Q / "dataset" / base; sd = 2640000 + n * 1000 + int(row); h, *g = sl.split("+")
        tx, rf = head_pass(bp, tuple(map(int, box.split(","))), [] if h == "none" else ([G.ANG[h]] if h in G.ANG else [G.H(G.HAIR[h].stem)]) + [G.ANG[x] for x in g], ex[0] if ex else "", sd, f)
        rec = dict(id=f.stem, row=f"QV2-{row}", attempt=n, model="FLUX.2 klein 4B", workflow=("region" if h == "none" else "head") + " drawn anew on " + base, steps=4, seed=sd, prompt=tx, box=box, base={base: T.sha(bp)}, inputs={p.name: T.sha(p) for p in rf}, sha256=T.sha(f), seconds=round(time.time() - t, 1), licence="see base image; head from Apache 2.0 model", made=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        with open(log, "a") as g_: g_.write(json.dumps(rec) + "\n")
        print("MADE", f.stem, rec["seconds"], flush=True); continue
    m, row = (4, a[2:]) if a.startswith("4:") else (9, a); n = len(past(row)) + 1; assert n <= 4, (row, "four attempts used"); v = next(A[k][row] for k in sorted(A, reverse=True) if k <= n and row in A[k])
    G.spec = lambda r, _n, v=v: v; f = O / f"QV2-{row}_a{n}_{m}b.png"; t = time.time(); s0 = G.seed; G.seed = lambda r, _n, mm: 2640000 + _n * 1000 + int(r); ps, rf = (G.four if m == 4 else G.nine)(row, n, f); G.seed = s0
    rec = dict(id=f.stem, row=f"QV2-{row}", attempt=n, model="FLUX.2 klein 9B FP8" if m == 9 else "FLUX.2 klein 4B", workflow=f"CCC 4.01 pass {ps}" if m == 9 else "direct ComfyUI graph", steps=20 if m == 9 else 4, seed=2640000 + n * 1000 + int(row), prompt=G.text(row, n), inputs={p.name: T.sha(p) for p in rf}, sha256=T.sha(f), seconds=round(time.time() - t, 1), licence="FLUX Non-Commercial v2.1 and PolyForm Noncommercial node (Q-R1, Q-R3)" if m == 9 else "Apache 2.0 model", made=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    with open(log, "a") as g: g.write(json.dumps(rec) + "\n")
    print("MADE", f.stem, rec["seconds"], flush=True)
print("FIX_BATCH_DONE", flush=True)
