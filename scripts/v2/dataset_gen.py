#!/usr/bin/env python3
"""Qira V2 dataset generation, rows of configs/v2_dataset_plan.json. Primary: Klein 9B in Mick's CCC 4.01 (pass 2701 with body picture, pass 2702 for close-ups); fallback: direct Klein 4B.
Inputs only from approved V2 references; no V1 picture, no side or three-quarter master. Every file gets a provenance record.
  dataset_gen.py list | run ATTEMPT ROW...      ROW = 001, or 4:001 for the 4B fallback"""
import copy, json, shutil, sys, time
import pilot as T, pilot_ccc as K, test9b as N
O = T.Q / "dataset"; O.mkdir(parents=True, exist_ok=True); H = lambda k: T.O / f"refs/head_{k}.png"; BACK = T.body("back")
HAIR = {"W": T.WAVY, "S": T.STRAIGHT, "P": T.TAIL, "B": T.BUN, "T": T.WET}; ANG = {"L": T.L34, "R": T.R34, "PL": T.LP, "PR": T.RP, "SM": T.SMILE}
HT = {"W": "Loose wavy dark hair, curtain bangs.", "S": "Long straight dark hair, middle part, no bangs.", "P": "Dark hair in a high ponytail, bare forehead.", "B": "Dark hair in a messy bun, bare forehead.", "T": "Wet dark hair slicked back, bare forehead."}
WHO = "the same 25-year-old woman"; FACE = " She looks 25: fresh young face, clear natural skin, green-hazel eyes. Same face as the reference. Realistic smartphone photo, neutral colours."; BODY = " Same body as the reference: full bust, narrow waist, very wide rounded hips, full thighs."
TALL, PORT = (960, 1344), (1024, 1280); SIZE = {}
# row: (hair, slot picture: H = head of the hairstyle reference or an angle, kind: B body / R rear / C close-up, text before the hair, text after the hair)
R = {
 "002": ("P", "PL", "B", "Side view photo from head to below the knees: {w} stands in strict left profile, nose pointing to the left edge, arms relaxed, serious calm look.", "Plain burgundy bikini. Beige studio backdrop, soft side light."),
 "005": ("S", "R", "B", "Photo from head to below the knees, both knees visible: {w} stands on a sandy beach, body and head turned three-quarters to the right, hands on her hips, calm neutral face.", "Plain navy bikini. Overcast sky."),
 "008": ("T", "H", "B", "Photo from head to below the knees, both knees visible: {w} stands beside a swimming pool, same wide hips as in the first image, facing the camera, arms relaxed, serious calm look.", "Plain olive bikini. Late golden sun, soft light on her face."),
 "001": ("W", "H", "B", "Photo from head to below the knees, both knees visible: {w}, facing the camera, relaxed, arms at her sides, calm neutral face.", "Plain black bikini. Light grey backdrop, soft window daylight."),
 "003": ("W", "PR", "B", "Photo from head to below the knees, both knees visible: {w} walking along the water, seen in right profile, face pointing right, soft smile.", "Plain emerald green bikini. Beach, golden hour."),
 "006": ("T", "H", "R", "Photo from behind, from head to below the knees: {w} stands with her back to the camera, face not visible, arms relaxed.", "Plain teal bikini, full-coverage bottoms. Beside a swimming pool, tree shade."),
 "010": ("P", "L", "R", "Photo from behind, from head to below the knees: {w} looks back over her shoulder with a playful smile, one hand holds a straw sun hat at her side.", "Plain white bikini, full-coverage bottoms. Beach, direct sun."),
 "011": ("T", "H", "B", "Photo from slightly below: {w} sits on the edge of a swimming pool, hands resting beside her, thoughtful look.", "Plain chocolate brown bikini. Evening, soft pool lights."),
 "013": ("W", "SM", "B", "Photo from head to below the knees, both knees visible: {w} jogging slowly in a park, turned slightly to the right, laughing, teeth visible.", "Grey matching sports set. Overcast daylight."),
 "015": ("W", "L", "B", "Photo from head to knees: {w} leaning against a gym wall, head turned three-quarters to the left, talking to someone off camera.", "Plum leggings and plum tank top. Window light and gym lamps."),
 "018": ("B", "R", "B", "Waist-up photo of {w} reading her smartphone, head turned three-quarters to the right, surprised, raised brows.", "White zip running top. City street, direct sun."),
 "019": ("S", "PL", "B", "Waist-up photo of {w} in left profile, face pointing left, stretching one arm across her chest, thoughtful.", "Navy running top. Park, golden hour."),
 "029": ("B", "SM", "B", "Waist-up front photo of {w} leaning on a kitchen counter, laughing, teeth visible.", "Navy striped long-sleeved top. Daylight and a warm lamp."),
 "030": ("W", "L", "B", "Waist-up photo of {w} with arms crossed, head turned three-quarters to the left, confident serious look.", "Black fitted bodysuit, black trousers. Hotel room, soft side light."),
 "035": ("P", "H", "B", "Photo from head to below the knees, both knees visible: {w} standing on a city street, facing the camera, hands in her jacket pockets, neutral face.", "Tan jacket, white t-shirt, black jeans. Overcast daylight."),
 "037": ("W", "L", "B", "Photo from head to knees: {w} in a coffee shop, turned three-quarters to the left, soft smile, waving with one hand.", "Yellow top, grey jeans. Window light and warm lamps."),
 "039": ("S", "R", "B", "Waist-up photo of {w} in a kitchen, arms crossed, head turned three-quarters to the right, annoyed frown.", "White shirt, blue jeans. Cool indoor light."),
 "043": ("W", "H", "R", "Full-length photo from behind: {w} walks towards tall hotel windows, back to the camera, face not visible.", "Long red evening dress. Bright backlight from the windows."),
 "044": ("S", "R", "B", "Photo from head to knees: {w} turning around in a night bar, head three-quarters to the right, surprised, one hand raised.", "Short black dress. Direct phone flash."),
 "056": ("W", "L", "B", "Waist-up photo of {w} sitting on a sofa, turned three-quarters to the left, soft smile.", "Cream cardigan over a white shirt. Living room, bright window behind her."),
 "020": ("W", "L", "C", "Head-and-shoulders photo of {w}, head turned three-quarters to the left, annoyed frown, holding a takeaway coffee.", "Plain black sports jacket, no logo. Coffee shop, cool light."),
 "023": ("W", "H", "C", "Close-up front portrait of {w}, calm neutral face.", "White ribbed t-shirt. Bedroom, soft window daylight."),
 "024": ("S", "L", "C", "Close-up portrait of {w}, head turned three-quarters to the left, soft smile, coffee cup near her chin.", "Dusty pink ribbed top. Coffee shop, window daylight."),
 "027": ("P", "R", "C", "Head-and-shoulders photo of {w}, head turned three-quarters to the right, talking, one hand raised.", "Rust long-sleeved top. Restaurant, warm light."),
 "040": ("W", "H", "C", "Selfie at arm's length of {w}, surprised, raised brows, mouth slightly open.", "Burgundy t-shirt. Living room in the evening, one lamp."),
 "047": ("P", "L", "C", "Head-and-shoulders photo of {w} from behind, looking back over her shoulder, lips parted as she speaks.", "Champagne satin slip dress. Hotel doorway, golden hour light."),
 "050": ("P", "L", "C", "Close-up portrait of {w}, head turned three-quarters to the left and slightly tilted, soft smile.", "Black halter dress. Restaurant, warm light."),
 "051": ("W", "H", "C", "Close-up portrait of {w} looking down shyly at the mug in her hands, eyes lowered, small smile.", "Oversized beige shirt. Living room, warm lamp."),
 "052": ("S", "H", "C", "Close-up front portrait of {w}, sad look, lips closed.", "Loose grey hoodie. Bedroom, soft window daylight."),
 "053": ("T", "H", "C", "Close-up portrait from slightly above: {w} rests her head on a white pillow, shy small smile, eyes lowered.", "White bathrobe. Bedroom, window daylight."),
 "054": ("W", "H", "C", "Head-and-shoulders photo from slightly below: {w} rests after training, neutral face.", "Oversized navy sweatshirt. Gym, bright window behind her."),
 "057": ("B", "H", "C", "Close-up front portrait of {w}, soft smile, one hand adjusting her scarf.", "Wool scarf, camel coat. Park, overcast daylight."),
 "060": ("W", "L", "C", "Head-and-shoulders photo of {w} from behind, glancing down over her shoulder, shy look.", "White knit scarf, grey wool coat. City street, overcast daylight.")}
OVER = {2: {
 "040": ("W", "H", "C", "Selfie of {w} at home, happily surprised: brows raised high, eyes wide open, mouth open in a small gasp, smooth forehead.", "Burgundy t-shirt. Living room in the evening, soft even lamp light on her face."),
 "044": ("S", "R", "B", "Photo from head to knees of {w} in a night bar, body and head three-quarters to the right, delighted surprise: brows raised, eyes wide, mouth open, one hand near her cheek.", "Short black sleeveless dress. Phone flash, dark bar behind her."),
 "018": ("B", "R", "U", "Waist-up photo of {w} looking at her smartphone, head turned three-quarters to the right, happily surprised, raised brows, mouth open.", "White zip running jacket, black leggings. City street, direct sun."),
 "019": ("S", "PL", "U", "Waist-up side photo of {w}, strict left profile, nose pointing to the left edge, stretching one arm across her chest, thoughtful.", "Navy running top, grey joggers. Park, golden hour."),
 "029": ("B", "SM", "U", "Waist-up front photo of {w} leaning on a kitchen counter, laughing, teeth visible.", "Navy striped long-sleeved top, blue jeans. Daylight and a warm lamp."),
 "056": ("W", "L", "U", "Waist-up photo of {w} sitting on a sofa, turned three-quarters to the left, soft smile.", "Cream cardigan over a white shirt, beige trousers. Living room, bright window behind her."),
 "006": ("T", "H", "R", "Photo from behind, from head to below the knees: {w} walks along a pool edge, face not visible, arms swinging slightly.", "Her long hair is soaking wet, straight and sleek, sticking to her back. Plain teal swimsuit bottoms with full coverage and teal bikini top. Tree shade."),
 "015": ("W", "L", "B", "Photo from head to knees: {w} leans one shoulder on a mirror wall in a gym, head turned three-quarters to the left, chatting with someone off camera, one hand gesturing.", "Plum leggings, loose plum tank top. Soft daylight and gym lamps."),
 "035": ("P", "H", "B", "Photo from head to knees: {w} stands on a city pavement, facing the camera, hands in her jacket pockets, relaxed neutral face, even light fair skin.", "Tan jacket, white t-shirt, black jeans. Soft bright overcast daylight."),
 "057": ("B", "H", "C", "Close-up front portrait of {w}, soft smile, one bare hand touching her scarf, no rings.", "Grey wool scarf, camel coat. Park, overcast daylight."),
 "001": ("W", "H", "B", "Keep the figure, hip width, pose and framing of the first image exactly, down to both knees: {w}, facing the camera, calm neutral face.", "Plain black bikini. Light grey studio backdrop, soft window daylight."),
 "003": ("W", "PR", "B", "Side view photo from head to below the knees: {w} walks along the water, strict right profile, nose pointing to the right edge, only one eye visible, soft smile.", "Plain emerald green bikini. Beach, golden hour.")},
 4: {"001": ("W", "H", "B", "Photo from head to below the knees of {w}, same wide hips and same standing pose as in the first image, facing the camera, arms at her sides, calm neutral face. Sharp photo, visible natural skin texture and pores.", "Plain matte black bikini. Plain light grey wall, soft window daylight.")},
 3: {"006": ("T", "H", "R", "Photo from behind, from head to below the knees: {w} walks along a pool edge, face not visible, arms swinging slightly.", "Her long hair is soaking wet, straight and sleek, sticking to her back. Simple teal bikini top and modest high-waisted full-coverage teal bikini bottoms. Tree shade."),
 "018": ("B", "R", "U", "Waist-up photo of {w} looking at her smartphone, head turned three-quarters to the right, mild pleasant surprise, brows slightly raised, lips parted.", "White zip running jacket, black leggings. City street, direct sun."),
 "057": ("B", "H", "C", "Close-up front portrait of {w}, soft smile, hands not visible.", "Plain grey wool scarf, camel coat. Park, soft bright overcast daylight."),
 "001": ("W", "H", "B", "New smartphone photo of {w} from head to below the knees, same figure and hip width as the first image, standing relaxed with her weight on one leg, facing the camera, calm neutral face, visible skin pores.", "Plain black bikini. Plain light grey studio wall, soft window daylight from the left.")}}                                                       # attempt -> row -> changed fields (same tuple), decided after review
def spec(row, n):
    v = R[row]
    for k in sorted(OVER):
        if k <= n and row in OVER[k]: v = OVER[k][row]
    return v
def text(row, n):
    h, s, k, a, b = spec(row, n); clothed = "bikini" not in b and k == "B"; rear = k == "R" and "not visible" in a
    return " ".join([a.format(w=WHO), HT[h] if not rear else HT[h].replace(", bare forehead", "").replace(", curtain bangs", ""), b]) + ("" if k == "C" else " Natural curvy figure: full bust, narrow waist, wide hips." if k == "U" else BODY) + (FACE if not rear else " Realistic smartphone photo, natural skin.")
def inputs(row, n):
    h, s, k, a, b = spec(row, n); body = BACK if k == "R" else HAIR[h]; head = H(HAIR[h].stem); return body, head, head if s == "H" else ANG[s]
def seed(row, n, m): return (2620000 if m == 9 else 2630000) + n * 1000 + int(row)
def nine(row, n, f):
    k = spec(row, n)[2]; PASS = "2702" if k in "CU" else "2701"; body, head, slot = inputs(row, n); S = json.load(open(N.J)); S = S.get("prompt", S); save = K.saves(S)[PASS]
    def put(nid, src): im = f"qira_v2/ds_{row}_{nid}.png"; shutil.copy(src, K.C / "input" / im); return {"class_type": "LoadImage", "inputs": {"image": im}}
    S["2653"] = put("2653", slot); S["535"] = put("535", body)
    if k == "R": S["562"]["inputs"]["image"] = ["9001", 0]; S["9001"] = put("9001", head)        # no face to crop in a rear view
    p = K.prune(S, save); p["547"]["inputs"]["string"] = ""; p[K.text_node(p, PASS)]["inputs"]["string"] = text(row, n); p[K.noise(p, PASS)]["inputs"]["noise_seed"] = seed(row, n, 9)
    W, Hh = SIZE.get(row) or (PORT if k in "CU" or "Waist" in spec(row, n)[3] else TALL); e = [v for q, v in p.items() if q.startswith(PASS + ":") and v["class_type"] == "EmptyFlux2LatentImage"]; e[0]["inputs"].update(width=W, height=Hh)
    import run_ccc_pilot as P
    h = P.run(K.B, p); assert h["status"]["status_str"] == "success", str(h["status"])[-900:]; q = h["outputs"][save]["images"][0]; shutil.copy(K.C / "output" / q["subfolder"] / q["filename"], f); json.dump(p, open(f.with_suffix(".json"), "w")); return PASS, [body, head, slot] if k == "R" else [body, slot]
def four(row, n, f):
    import body3 as b
    k = spec(row, n)[2]; body, head, slot = inputs(row, n); r = [head] + ([slot] if slot != head else []); r = ([body] if k != "C" and "bikini" in spec(row, n)[4] else []) + r; W, Hh = SIZE.get(row) or (PORT if k in "CU" or "Waist" in spec(row, n)[3] else TALL)
    b.gen(f, text(row, n), r, seed(row, n, 4), w=W, h=Hh); return "direct", r
if __name__ == "__main__":
    if sys.argv[1] == "list":
        for x in R: print(x, len(text(x, 1).split()), text(x, 1)); assert all(p.exists() for p in inputs(x, 1))
    if sys.argv[1] == "run":
        sys.path.insert(0, "/workspace/acfs/scripts/generation"); n = int(sys.argv[2])
        for a in sys.argv[3:]:
            m, row = (4, a[2:]) if a.startswith("4:") else (9, a); name = f"QV2-{row}_{'f' if m == 4 else 'n'}{n}"; f = O / f"{name}.png"
            if f.exists(): print("skip", name); continue
            t = time.time(); ps, r = (four if m == 4 else nine)(row, n, f)
            rec = dict(id=name, row=f"QV2-{row}", model="FLUX.2 klein 9B FP8" if m == 9 else "FLUX.2 klein 4B", workflow=f"CCC 4.01 pass {ps}" if m == 9 else "direct ComfyUI graph", steps=20 if m == 9 else 4, seed=seed(row, n, m), prompt=text(row, n), inputs={p.name: T.sha(p) for p in r}, sha256=T.sha(f), seconds=round(time.time() - t, 1), licence="FLUX Non-Commercial v2.1 and PolyForm Noncommercial node (Q-R1, Q-R3)" if m == 9 else "Apache 2.0 model", made=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
            with open(O / "provenance.jsonl", "a") as g: g.write(json.dumps(rec) + "\n")
            print("MADE", name, rec["seconds"], flush=True)
        print("BATCH_DONE", n, flush=True)
