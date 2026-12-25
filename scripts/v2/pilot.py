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
ID = " The same woman as in the reference images: same eyes, nose, lips, jaw and natural brows, 25 years old, real skin with fine pores. "; END = " Photorealistic smartphone photograph, true-to-life colour, no text or logos."
FIG = "Same natural figure as in the reference: full bust, defined waist, rounded hips. "
# id: (references with their role in order, prompt). Head crops are cut from the hairstyle references so that all inputs show the face large.
S = {
 "QV2-002": ([(TAIL, "head"), (LP, "all"), (body("side"), "all")], "Full-body photo from the side, true left profile, nose pointing to the left. Her hair is in a high ponytail, forehead bare. She stands relaxed with her arms at her sides, serious and confident, in a plain burgundy bikini. Plain beige photo studio, soft light from one side." + ID + FIG),
 "QV2-005": ([(STRAIGHT, "head"), (R34, "all"), (body("front"), "all")], "Full-body photo, her body and head turned three-quarters to the right, nose pointing to the right. Long straight hair with a middle part, no bangs. She stands with hands on hips and a neutral face, in a plain navy bikini, on a sandy beach under an overcast sky." + ID + FIG),
 "QV2-008": ([(WET, "head"), (body("front"), "all")], "Full-body photo from the front. Her wet hair is slicked back, forehead bare. She stands beside a swimming pool in a plain olive bikini, one hand smoothing her wet hair, serious and confident, golden late sunlight." + ID + FIG),
 "QV2-016": ([(BUN, "head"), (body("front"), "all")], "Mirror selfie, knees up. Her hair is in a messy bun, forehead bare. She holds a black smartphone beside her face with one hand, face fully visible, neutral look at the phone screen, in sage green leggings and a matching crop top. Gym with cool ceiling light." + ID + FIG),
 "QV2-025": ([(BUN, "head"), (RP, "all")], "Close-up portrait from the side, her nose pointing to the right. Her hair is in a messy bun, forehead bare, ear visible. She looks thoughtfully out of a window, in a charcoal turtleneck. Living room, soft side light with natural shadow on the cheek." + ID),
 "QV2-026": ([(WAVY, "head"), (L34, "all")], "Close-up portrait. She looks up with raised chin and a surprised face: raised brows, wide eyes, lips slightly open. Loose wavy hair with curtain bangs, cream fitted knit. City street at night, warm shop lights on her face, blurred lights behind." + ID),
 "QV2-034": ([(BUN, "head"), (SMILE, "all"), (body("front"), "all")], "Full-body photo from slightly above. She sits cross-legged on a blanket in a park, laughing openly with visible natural teeth, hands resting on her knees. Messy bun, forehead bare, light blue jeans, plain red t-shirt, bare feet. Dappled shade under trees." + ID),
 "QV2-036": ([(STRAIGHT, "head"), (R34, "all"), (body("front"), "all")], "Photo from the knees up, her head turned three-quarters to the right. Long straight hair with a middle part, no bangs. She leans against a brick wall, serious and confident, in a black leather jacket, white top and dark jeans. City street at night, street-lamp light." + ID),
 "QV2-046": ([(WAVY, "head"), (SMILE, "all"), (body("front"), "all")], "Waist-up photo from the front. She laughs openly at a restaurant table, natural teeth, both hands open in the middle of a gesture. Loose wavy hair with curtain bangs, blue wrap dress. Warm evening light, blurred tables behind." + ID),
 "QV2-049": ([(WAVY, "head")], "Close-up portrait from the front with direct smartphone flash. She winks: one eye closed, the other open, playful closed smile, chin slightly lowered. Loose wavy hair with curtain bangs, dark purple dress. Dark bar at night behind her." + ID)}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def refs(i):
    from PIL import Image
    out = []; (O / "refs").mkdir(parents=True, exist_ok=True)
    for p, role in S[i][0]:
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
def gen(n, ids):
    import body3 as b
    for i in ids or S:
        k = f"{i}_d{n}"
        if k in ledger() or (i in CCC_SCENES and n > 3): print("skip", k); continue
        ledger(k); b.gen(O / f"{k}.png", S[i][1] + END, refs(i), 2616000 + n * 100 + int(i[-3:]), w=SZ[0], h=SZ[1])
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
        b.gen(T / f"{k}_face.png", "Make the first image a sharp real photograph. Keep the head angle, pose, expression, hair and light exactly." + ID + END, [g, *refs(i)[:2]], 2617000 + int(i[-3:]), start=.60, init=g, w=SZ[0], h=SZ[1])
        a = np.asarray(im).astype(float); r = np.asarray(Image.open(T / f"{k}_face.png").convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(float); m = np.zeros(a.shape[:2]); q = max(6, (x1 - x0) // 10); m[y0 + q:y1 - q, x0 + q:x1 - q] = 1; m = gaussian_filter(m, q / 2.5)[..., None]; c = a.copy(); c[y0:y1, x0:x1] = r; Image.fromarray(np.clip(a * (1 - m) + c * m, 0, 255).astype(np.uint8)).save(O / f"{k}_f.png"); print("FACE", k)
if __name__ == "__main__":
    c = sys.argv[1]; O.mkdir(parents=True, exist_ok=True)
    if c == "check": check()
    if c == "gen": check(); gen(int(sys.argv[2]), sys.argv[3:])
    if c == "faces": faces(sys.argv[2])
