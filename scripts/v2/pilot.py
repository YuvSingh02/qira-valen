#!/usr/bin/env python3
"""Qira V2 pilot: 10 scenes, at most 6 candidates each, 60 in total (ledger). Direct klein 4B, 4 steps, against Mick's CCC 4.01 on two scenes (3 + 3 there).
Only clean inputs: V2 masters, hairstyle references, approved facial references. No V1, no Candidate 2 of the old side / three-quarter heads.
  pilot.py check|gen ROUND [ids]|faces BOXES.json|ccc_inspect|ccc|sheets     (run on the GPU box)"""
import hashlib, json, sys
from pathlib import Path
Q = Path("/workspace/qira_v2"); O = Q / "pilot"; M = Q / "masters/final"; HR = Q / "hair_refined/final"; FR = Q / "face_refs"; PRF = Q / "profile_refs"; SZ = (1024, 1280); CCC_SCENES = ("QV2-036", "QV2-046")
body = lambda v: M / f"QIRA_V2_master_{v}.png"; hair = lambda n: HR / f"QIRA_V2_hairref_{n}.png"
WAVY, STRAIGHT, TAIL, BUN, WET = (hair(n) for n in ("1_original_wavy", "2_straight_middle_part", "3_high_ponytail", "4_messy_bun", "5_wet_slicked_back"))
SMILE, L34, R34, LP, RP = FR / "smile_2.png", FR / "left34_2.png", FR / "right34_2.png", FR / "leftprofile_1.png", FR / "rightprofile_2.png"        # owner's primary photographic references
GEOMETRY_ONLY = {"left": PRF / "leftprofile_4.png", "right": PRF / "rightprofile_5.png"}                                                            # looked at when judging nose and jaw; never a model input
ID = " Same 25-year-old woman as in the references, identical face, real skin texture."; END = " Photorealistic smartphone photo."
FIG = " Same body proportions as in the reference."
# id: (references with their role in order, prompt). Head crops are cut from the hairstyle references so that all inputs show the face large.
S = {
 "QV2-002": ([(TAIL, "head"), (LP, "all"), (body("side"), "all")], "Full-body left profile photo, nose pointing left. High ponytail, bare forehead, serious look. She stands relaxed, arms down, plain burgundy bikini. Beige photo studio, soft side light." + ID + FIG),
 "QV2-005": ([(STRAIGHT, "head"), (R34, "all"), (body("front"), "all")], "Full-body photo, turned three-quarters to the right. Long straight hair, middle part, no bangs, neutral face. Hands on hips, plain navy bikini. Sandy beach, overcast sky." + ID + FIG),
 "QV2-008": ([(WET, "head"), (body("front"), "all")], "Full-body front photo. Wet slicked-back hair, bare forehead, serious look. One hand smooths her hair, plain olive bikini. Beside a swimming pool, golden late sun." + ID + FIG),
 "QV2-016": ([(BUN, "head"), (body("front"), "all")], "Mirror selfie, knees up. Messy bun, bare forehead, neutral look at her phone. One hand holds a black smartphone beside her face. Sage green leggings and crop top. Gym, cool ceiling light." + ID + FIG),
 "QV2-025": ([(BUN, "head"), (RP, "all")], "Close-up right profile, nose pointing right. Messy bun, bare forehead, thoughtful look out of a window. Charcoal turtleneck. Living room, soft side light." + ID),
 "QV2-026": ([(WAVY, "head"), (L34, "all")], "Close-up portrait. Surprised face looking up: raised brows, wide eyes, lips slightly open. Loose wavy hair, curtain bangs, cream knit. City street at night, warm shop lights." + ID),
 "QV2-034": ([(BUN, "head"), (SMILE, "all"), (body("front"), "all")], "Full-body photo from slightly above. She sits cross-legged on a park blanket, laughing, teeth visible, hands on her knees. Messy bun, bare forehead, light jeans, red t-shirt. Tree shade." + ID),
 "QV2-036": ([(STRAIGHT, "head"), (R34, "all"), (body("front"), "all")], "Knees-up photo, head turned three-quarters to the right. Long straight hair, middle part, no bangs, serious look. She leans on a brick wall, black leather jacket, dark jeans. City street at night." + ID),
 "QV2-046": ([(WAVY, "head"), (SMILE, "all"), (body("front"), "all")], "Waist-up front photo. She laughs openly at a restaurant table, teeth visible, both hands open in a gesture. Loose wavy hair, curtain bangs, blue wrap dress. Warm evening light." + ID),
 "QV2-049": ([(WAVY, "head")], "Close-up front portrait, direct phone flash. Playful wink: one eye closed, one open, closed smile. Loose wavy hair, curtain bangs, dark purple dress. Dark bar at night." + ID)}
CURVE = " Natural curvy figure: full bust, defined waist, rounded hips."; WHOLE = " Whole body in frame from head to bare feet, camera far back."
# changes decided after looking at the round before; everything else stays as in S. The two comparison scenes keep their wording, only the references change.
OVER = {2: {
 "QV2-002": ([(TAIL, "head"), (LP, "all"), (body("side"), "all")], "Full-length left profile photo, nose pointing left." + WHOLE + " High ponytail, bare forehead, serious look. She stands relaxed, arms down, plain burgundy bikini. Beige photo studio, soft side light." + ID + FIG),
 "QV2-005": ([(STRAIGHT, "head"), (R34, "all"), (body("front"), "all")], "Full-length photo, body turned slightly to the right, both eyes visible." + WHOLE + " Long straight hair, middle part, no bangs, neutral face. Hands on hips, plain navy bikini. Sandy beach, overcast sky." + ID + FIG),
 "QV2-008": ([(WET, "all"), (WET, "head")], "Same woman, same body, new photo. Wet slicked-back hair, bare forehead, serious look. She has two arms: one hand touches her hair, the other arm hangs down. Plain olive bikini. Beside a swimming pool, golden late sun." + ID + WHOLE),
 "QV2-016": ([(BUN, "head"), (SMILE, "all")], "Mirror selfie, she stands, knees up. Black smartphone held low at chest height, her whole face visible. Messy bun, bare forehead, neutral closed mouth. Sage green leggings and sage green crop top. Gym, cool ceiling light." + ID + CURVE),
 "QV2-034": ([(BUN, "head"), (SMILE, "all")], "Full-body photo from slightly above. She sits cross-legged on a park blanket, laughing, teeth visible, one hand on each knee. Messy bun, bare forehead, light jeans, red t-shirt. Tree shade." + ID + CURVE),
 "QV2-036": ([(STRAIGHT, "head"), (R34, "all")], S["QV2-036"][1]),
 "QV2-046": ([(WAVY, "head"), (SMILE, "all")], S["QV2-046"][1]),
 "QV2-049": ([(WAVY, "head")], "Close-up front portrait, direct phone flash. She winks at the camera: her left eye is wide open, only her right eye is shut. Playful closed smile. Loose wavy hair, curtain bangs, dark purple dress. Dark bar at night." + ID)}}
BODY = " Keep the body of the first image exactly: full bust, clearly defined waist, wide rounded hips, full thighs."
OVER[3] = {
 "QV2-002": ([(body("side"), "all"), (TAIL, "head"), (LP, "all")], "Full-length left profile photo, nose pointing left." + WHOLE + " High ponytail, bare forehead, serious look. She stands relaxed, arms down, plain burgundy bikini. Beige photo studio, soft side light." + ID + BODY),
 "QV2-005": ([(STRAIGHT, "all"), (STRAIGHT, "head"), (R34, "all")], "Same woman, new photo, head and body turned slightly to the right, both eyes visible." + WHOLE + " Long straight hair, middle part, no bangs, neutral face. Hands on hips, plain navy bikini with straps. Sandy beach, overcast sky." + ID + BODY),
 "QV2-008": ([(WET, "all"), (WET, "head")], OVER[2]["QV2-008"][1] + BODY)}
OVER[4] = {"QV2-005": ([(STRAIGHT, "all"), (STRAIGHT, "head")], "Same woman, same face, same body, new photo. Head turned only a little to the right, both green-hazel eyes looking at the camera." + WHOLE + " Long straight dark hair, middle part, no bangs, soft neutral face. Hands on hips, plain navy bikini. Sandy beach, overcast sky." + ID + BODY)}
OVER[5] = {"QV2-005": ([(STRAIGHT, "all"), (R34, "all"), (STRAIGHT, "head")], "The woman of the first image, new photo. Her face is seen three-quarters from the right side like in the second image, both eyes visible." + WHOLE + " Long straight dark hair, middle part, no bangs, neutral face. Hands on hips, plain navy bikini. Sandy beach, overcast sky." + ID + BODY)}
def scene(i, n):
    """newest wording and references up to round n"""
    v = S[i]
    for k in sorted(OVER):
        if k <= n and i in OVER[k]: v = OVER[k][i]
    return v
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def refs(i, n=1):
    from PIL import Image
    out = []; (O / "refs").mkdir(parents=True, exist_ok=True)
    for p, role in scene(i, n)[0]:
        if role == "all": out.append(p); continue
        q = O / "refs" / f"head_{p.stem}.png"
        if not q.exists(): Image.open(p).convert("RGB").crop((433, 10, 793, 460)).resize(SZ, Image.LANCZOS).save(q)
        out.append(q)
    return out
def ledger(add=None):
    f = O / "ledger.json"; L = json.loads(f.read_text()) if f.exists() else []
    if add:
        assert add not in L and len(L) < 60 and sum(x.split("_")[0] == add.split("_")[0] for x in L) < 6, "pilot limit reached"; L.append(add); f.write_text(json.dumps(L))
    return L
def check():
    assert sha(body("front")).startswith("f85f5e7d803e73fb") and sha(WAVY) == sha(body("front")); bad = [str(p) for i in S for p, _ in S[i][0] if not p.exists()] + [str(p) for p in GEOMETRY_ONLY.values() if not p.exists()]; assert not bad, bad
    for i in S: print(i, len(S[i][1].split()), "words", [p.stem for p, _ in S[i][0]])
    print("CHECK_OK", len(S), "scenes, used", len(ledger()), "of 60")
def done():
    """scenes with a satisfactory direct result: written by the reviewer after each round, no further attempts"""
    f = O / "accepted.json"; return json.loads(f.read_text()) if f.exists() else []
def gen(n, ids):
    import body3 as b
    for i in ids or S:
        k = f"{i}_d{n}"
        if k in ledger() or (i in CCC_SCENES and n > 3) or i in done(): print("skip", k); continue
        ledger(k); b.gen(O / f"{k}.png", scene(i, n)[1] + END, refs(i, n), 2616000 + n * 100 + int(i[-3:]), w=SZ[0], h=SZ[1])
    row(n)
def row(n):
    from PIL import Image, ImageDraw
    I = Image.new("RGB", (5 * 516, 2 * 664), (12, 12, 12)); d = ImageDraw.Draw(I)
    for j, i in enumerate(S):
        p = O / f"{i}_d{n}.png"; x, y = j % 5 * 516, j // 5 * 664; d.text((x + 6, y + 4), f"{i} d{n}", fill=(255, 210, 0))
        if p.exists(): I.paste(Image.open(p).convert("RGB").resize((512, 640), Image.LANCZOS), (x, y + 22))
    I.save(O / f"round{n}.jpg", quality=90); print("ROUND_DONE", n, "used", len(ledger()), "of 60")
def faces(boxes):
    """second pass: small faces are redrawn at higher resolution from the same references. Boxes are read by eye from the finished picture. Not a new candidate."""
    import numpy as np, body3 as b, masters as K
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    for k, (x0, y0, x1, y1) in json.load(open(boxes)).items():
        i = k.split("_")[0]; im = Image.open(O / f"{k}.png").convert("RGB"); T = O / "tmp"; T.mkdir(exist_ok=True); g = T / f"{k}_crop.png"; im.crop((x0, y0, x1, y1)).resize(SZ, Image.LANCZOS).save(g)
        b.gen(T / f"{k}_face.png", "Redraw the first image as a sharp real photograph. Same head angle, hairstyle, light and background. Her face is exactly the woman in the other images: green-hazel eyes, same brows, nose, lips and jaw." + ID + END, [g, *refs(i)[:2]], 2617000 + int(i[-3:]), start=.82, init=g, w=SZ[0], h=SZ[1])
        a = np.asarray(im).astype(float); r = np.asarray(Image.open(T / f"{k}_face.png").convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(float); m = np.zeros(a.shape[:2]); q = max(6, (x1 - x0) // 10); m[y0 + q:y1 - q, x0 + q:x1 - q] = 1; m = gaussian_filter(m, q / 2.5)[..., None]; c = a.copy(); c[y0:y1, x0:x1] = r; Image.fromarray(np.clip(a * (1 - m) + c * m, 0, 255).astype(np.uint8)).save(O / f"{k}_f.png"); print("FACE", k)
if __name__ == "__main__":
    c = sys.argv[1]; O.mkdir(parents=True, exist_ok=True)
    if c == "check": check()
    if c == "gen": check(); gen(int(sys.argv[2]), sys.argv[3:])
    if c == "faces": faces(sys.argv[2])
