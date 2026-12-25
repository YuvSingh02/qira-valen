#!/usr/bin/env python3
"""Five facial references from the approved V2 front master only (Klein 4B, 4 steps). No V1 image, no Candidate 2, no mirroring, no pasted pixels.
A ledger stops at 3 candidates per reference and 15 generations in total.   face_refs.py ref|gen ROUND|sheet MASTER OUT"""
import sys, json, hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import body3 as b
cmd, F, O = sys.argv[1], Path(sys.argv[-2]), Path(sys.argv[-1]); O.mkdir(parents=True, exist_ok=True); SZ = (1024, 1280); SHA = "f85f5e7d803e73fb"
SAME = ("Keep her identity exactly as in the image: same green-hazel eyes, same nose length and shape, same lips, cheekbones, jaw and chin, same natural brows. She is 25 years old with even, clear skin and natural pores. "
        "Same thick dark brown hair in loose natural waves with soft curtain bangs. ")
END = "Head and shoulders, plain light grey wall, soft daylight from the window on the left, royal blue straps. Photorealistic photograph, 85mm lens, true-to-life colour, no smoothing, no make-up change."
V = dict(
 smile="The same woman facing the camera, now with a relaxed open smile that shows her natural upper teeth: even, slightly irregular real teeth, normal size, natural off-white. Her cheeks lift gently and her eyes stay open. ",
 left34="The same woman photographed from a new camera position: a three-quarter view with her head and shoulders turned 45 degrees towards the left edge of the picture, nose pointing to the left. We see more of her left cheek; the far cheek is narrow. Calm, closed mouth, eyes looking the way she faces. ",
 right34="The same woman photographed from a new camera position: a three-quarter view with her head and shoulders turned 45 degrees towards the right edge of the picture, nose pointing to the right. We see more of her right cheek; the far cheek is narrow. Calm, closed mouth, eyes looking the way she faces. ",
 leftprofile="The same woman photographed exactly from the side: a true 90 degree profile, her nose pointing to the left edge of the picture. Only one eye is visible. The outline of forehead, nose, lips and chin stands clear against the wall. Calm, closed mouth. ",
 rightprofile="The same woman photographed exactly from the side: a true 90 degree profile, her nose pointing to the right edge of the picture. Only one eye is visible. The outline of forehead, nose, lips and chin stands clear against the wall. Calm, closed mouth. ")
# per round: seed offset, references used, prompt additions decided after looking at the round before
TONE = "Hair the same warm dark brown as in the images, soft low-contrast light. The second image is a close view of the same face: match it. "
T34 = "The same woman, head turned only halfway between a front view and a profile, about 40 degrees, nose pointing towards the {0} side of the picture. Both eyes are completely visible, the far eye slightly narrower, and the far cheek is still visible. {1}Calm closed mouth with the same very slight smile. "
PRO = "Side-on portrait of the same woman, like a coin portrait: the camera is exactly beside her head, a strict 90 degree side view, nose pointing towards the {0} edge of the picture. Only the near eye exists in the picture, seen from the side; the far eye, far eyelashes and far cheek are completely hidden. Clear outline of forehead under the bangs, straight nose of the same length, lips and rounded chin. {1}Calm closed mouth. "
ROUNDS = {1: dict(refs=("head",), add={}),
 2: dict(refs=("head", "face"), add={k: TONE for k in V}, text=dict(
   smile="The same woman facing the camera, now with a gentle, relaxed open smile, softer than a laugh, that shows her upper teeth: natural real teeth with small individual differences, ordinary size, natural off-white. Forehead relaxed and smooth, eyes open. ",
   left34=T34.format("left", ""), right34=T34.format("right", "She looks towards the right, away from the window; her right cheek is nearest to the camera. "),
   leftprofile=PRO.format("left", ""), rightprofile=PRO.format("right", "She faces right, away from the window. ")))}
YOUNG = "She clearly looks 25: fresh face, soft full cheeks, smooth under-eyes and forehead, soft folds beside the mouth as faint as in the images. "
NOSE = "Her nose is small to medium, straight, with a soft slightly rounded tip that projects only moderately. Soft rounded chin and gentle jaw. "
ROUNDS[3] = dict(refs=("head", "face"), text=ROUNDS[2]["text"], add=dict(smile=TONE + YOUNG + "Lips and mouth width as in the images, teeth not bright white. ", left34=TONE + YOUNG + NOSE, right34=TONE + YOUNG + NOSE, leftprofile=TONE + YOUNG + NOSE, rightprofile=TONE + YOUNG + NOSE))
def main():
    assert hashlib.sha256(F.read_bytes()).hexdigest().startswith(SHA), "not the approved front master"
    im = Image.open(F).convert("RGB"); R = {"head": O / "ref_head.png", "face": O / "ref_face.png"}; im.crop((413, 50, 813, 550)).resize(SZ, Image.LANCZOS).save(R["head"]); im.crop((501, 120, 725, 400)).resize(SZ, Image.LANCZOS).save(R["face"])
    if cmd == "gen":
        n = int(sys.argv[2]); r = ROUNDS[n]; led = O / "ledger.json"; L = json.loads(led.read_text()) if led.exists() else []
        for i, (k, t) in enumerate(V.items()):
            name = f"{k}_{n}"
            if name in L: print("skip", name); continue
            assert len(L) < 15 and sum(x.startswith(k + "_") for x in L) < 3, "generation limit reached"
            L.append(name); led.write_text(json.dumps(L)); b.gen(O / f"{name}.png", r.get("text", {}).get(k, t) + SAME + r["add"].get(k, "") + END, [R[x] for x in r["refs"]], 2614000 + n * 100 + i, w=SZ[0], h=SZ[1])
        S = Image.new("RGB", (6 * 516, 640)); [S.paste(Image.open(p).convert("RGB").resize((512, 640), Image.LANCZOS), (i * 516, 0)) for i, p in enumerate([R["head"], *(O / f"{k}_{n}.png" for k in V)])]; S.save(O / f"round{n}.jpg", quality=91); print("ROUND_DONE", n, "used", len(L), "of 15")
if __name__ == "__main__": main()
