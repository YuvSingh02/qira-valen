#!/usr/bin/env python3
"""Qira V2 dataset plan: 60 planned images, balance checks, draft captions, workbook. Planning only, generates no image.   dataset_plan.py OUT.xlsx"""
import json, random, sys
from collections import Counter, defaultdict
HAIR = dict(W="Original wavy", S="Straight, middle part", P="High ponytail", B="Messy bun", T="Wet, slicked back")
HCAP = dict(W="loose wavy hair and curtain bangs", S="straight hair with a middle part and no bangs", P="hair in a high ponytail, forehead bare", B="hair in a messy bun, forehead bare", T="wet hair slicked back, forehead bare")
HREF = dict(W="hairref_1_original_wavy", S="hairref_2_straight_middle_part", P="hairref_3_high_ponytail", B="hairref_4_messy_bun", T="hairref_5_wet_slicked_back")
FR = dict(CU="Facial close-up", HS="Head and shoulders", WU="Waist-up", TQ="Three-quarter body", FB="Full body")
VW = dict(FR="Straight frontal", QL="Left three-quarter", QR="Right three-quarter", PL="Left profile", PR="Right profile", EL="Slightly elevated", LO="Slightly low", OS="Over the shoulder", RE="Rear", SE="Selfie", UP="Looking upwards", DN="Looking downwards")
EX = dict(ne="Neutral, relaxed", sm="Soft natural smile", la="Genuine laughter", se="Confident, serious", pl="Playful or winking", su="Surprised", sh="Shy, looking down", co="Mid-conversation", th="Thoughtful", sa="Sad", an="Annoyed", nv="Not visible")
LI = dict(wd="Soft window daylight", ds="Direct sunlight", gh="Golden hour", oc="Overcast", wi="Warm indoor", ci="Cool indoor", ev="Evening or night", fl="Smartphone flash", sd="Side light", bl="Backlight", ps="Partial shade", mx="Mixed indoor and outdoor")
CL = dict(bi="Opaque bikini", ac="Fitted activewear", fc="Fitted casual", je="Jeans and everyday", dr="Dress or evening", lo="Loose or layered", wn="Winter")
R = """
bi FB W FR ne wd|Neutral studio|plain black bikini|relaxed standing, arms at her sides
bi FB P PL se sd|Neutral studio|burgundy bikini|standing in full profile, arms relaxed
bi FB W PR sm gh|Beach|emerald green bikini|walking along the water
bi FB B QL la ds|Swimming pool|coral bikini|candid step along the pool edge
bi FB S QR ne oc|Beach|navy bikini|standing with hands on hips
bi FB T RE nv ps|Swimming pool|teal bikini|standing with her back to the camera
bi FB W RE nv bl|Beach|red bikini|walking away from the camera
bi FB T FR se gh|Swimming pool|olive bikini|standing, one hand smoothing her wet hair
bi TQ B FR sm mx|Hotel|pale yellow bikini|leaning on a balcony rail
bi TQ P OS pl ds|Beach|white bikini|holding a sun hat at her side
bi TQ T LO th ev|Swimming pool|chocolate brown bikini|sitting on the pool edge
bi WU W SE pl ps|Beach|floral print bikini|taking a selfie at arm's length
ac FB W QR la oc|Park|grey matching sports set|candid slow jog
ac FB S FR se ci|Gym|black leggings and sports top|standing with hands on hips
ac TQ W QL co mx|Gym|plum leggings and tank top|leaning against a wall, talking to someone off camera
ac TQ B SE ne ci|Gym|sage green leggings and crop top|mirror selfie with a smartphone
ac TQ P EL sm wd|Living room|terracotta yoga set|sitting cross-legged on a mat
ac WU B QR su ds|City street|white zip running top|reading her smartphone
ac WU S PL th gh|Park|navy running top|stretching one arm across her chest
ac HS W QL an ci|Coffee shop|black sports jacket|holding a takeaway coffee
ac HS T FR la fl|Neutral studio|bright teal sports top|a towel around her neck
ac CU P QR ne wi|Kitchen|heather grey sports top|resting her chin on one hand
fc CU W FR ne wd|Bedroom|white ribbed t-shirt|sitting still
fc CU S QL sm wd|Coffee shop|dusty pink ribbed top|holding a coffee cup near her chin
fc CU B PR th sd|Living room|charcoal turtleneck|looking out of the window
fc CU W UP su ev|City street|cream fitted knit|looking up at city lights
fc HS P QR co wi|Restaurant|rust long-sleeved top|one hand raised in conversation
fc HS W DN sh wi|Bedroom|lilac fitted t-shirt|tucking hair behind her ear
fc WU B FR la mx|Kitchen|navy striped top|leaning on the counter
fc WU W QL se sd|Hotel|black fitted bodysuit and trousers|standing with arms crossed
fc TQ S OS sm oc|City street|olive fitted knit and trousers|turning towards the camera
fc FB P FR pl fl|Living room|brown fitted top and trousers|sitting on a chair
je FB W QL sm gh|City street|blue jeans and a white t-shirt|walking naturally
je FB B EL la ps|Park|light jeans and a red t-shirt|sitting cross-legged on a blanket
je FB P FR ne oc|City street|black jeans and a tan jacket|standing with hands in pockets
je TQ S QR se ev|City street|dark jeans and a leather jacket|leaning against a brick wall
je TQ W QL sm mx|Coffee shop|grey jeans and a yellow top|waving to someone
je WU S EL co wd|Coffee shop|denim shirt|talking at a table with open hands
je WU S QR an ci|Kitchen|white shirt and blue jeans|standing with arms crossed
je HS W SE su ev|Living room|burgundy t-shirt|taking a selfie
je CU W PR ne oc|Park|denim jacket|standing still
je CU B QL sa sd|Bedroom|pale blue shirt|sitting by the bed
dr FB W RE nv bl|Hotel|long red evening dress|walking towards tall windows
dr TQ S QR su fl|Nightlife|short black dress|turning mid-step, one hand raised
dr WU T QR se sd|Restaurant|dark green satin dress|sitting at a table
dr WU W FR la wi|Restaurant|blue wrap dress|open hands in mid-gesture
dr HS P OS co gh|Hotel|champagne slip dress|pausing in a doorway
dr HS W LO th ev|Nightlife|silver evening top|leaning on a bar
dr CU W FR pl fl|Nightlife|dark purple dress|chin slightly lowered
dr CU P QL sm wi|Restaurant|black halter dress|head slightly tilted
lo CU W DN sh wi|Living room|oversized beige shirt|holding a mug
lo CU S FR sa wd|Bedroom|loose grey hoodie|sitting on the floor
lo CU T EL sh wd|Bedroom|white bathrobe|reclining on a pillow
lo HS W LO ne bl|Gym|oversized navy sweatshirt|resting after training
lo HS B QR an ci|Kitchen|loose green cardigan|looking up from the counter
lo WU W QL sm bl|Living room|layered cream cardigan and shirt|sitting on a sofa
wn CU B FR sm oc|Park|wool scarf and camel coat|adjusting her scarf
wn CU P QR ne ds|City street|orange puffer jacket|standing in the sun
wn CU W PL sa bl|Park|dark wool coat|looking into the distance
wn HS W OS sh oc|City street|white knit scarf and grey coat|glancing down over her shoulder
"""
PILOT = {2: "True profile, face hidden side, whole body", 5: "Straight hair and body at three-quarter", 8: "Wet hair, bare forehead, small face in a full-body frame", 16: "Mirror selfie: hand, phone and reflection",
         25: "Right profile close-up with bun, side of the nose never seen in C5", 26: "Raised chin, surprise, night light", 34: "Laugh with teeth, raised camera, crossed legs, both hands", 36: "Straight hair at night, serious look, leaning pose", 46: "Open laugh and hands under warm light", 49: "Wink under flash at close range"}
rows = []
for i, l in enumerate(R.strip().splitlines(), 1):
    k, env, out, pose = l.split("|"); c, f, h, v, e, li = k.split(); rows.append(dict(n=i, c=c, f=f, h=h, v=v, e=e, l=li, env=env, out=out, pose=pose))
WANT = dict(h=dict(W=24, S=10, P=10, B=10, T=6), f=dict(CU=15, HS=10, WU=10, TQ=10, FB=15), c=dict(bi=12, ac=10, fc=10, je=10, dr=8, lo=6, wn=4), e=dict(ne=12, sm=10, la=6, se=6, pl=4, su=4, sh=4, co=4, th=4, sa=3, an=3, nv=0)); REC = json.loads(json.dumps(WANT)); REC["e"].update(ne=9, nv=3)
def check():
    bad = 0
    for k in WANT:
        c = Counter(r[k] for r in rows)
        for x, n in REC[k].items():
            if c[x] != n: print("MISMATCH", k, x, c[x], "want", n); bad += 1
    print("rows", len(rows), "views", dict(Counter(r["v"] for r in rows)), "\nlight", dict(Counter(r["l"] for r in rows)), "\nenv", dict(Counter(r["env"] for r in rows)))
    keys = dict(h="hair", c="clothes", e="expression", l="light", env="place", v="view", f="framing")
    for a in keys:
        for b in keys:
            if a < b:
                for x, n in Counter(r[a] for r in rows).items():
                    y, m = Counter(r[b] for r in rows if r[a] == x).most_common(1)[0]
                    if n >= 4 and m / n > .5: print("LINK", keys[a], x, "->", keys[b], y, f"{m}/{n}")
    assert len({r["out"] for r in rows}) == 60; return bad
def difficulty(r):
    s = (r["f"] in ("FB", "TQ")) + (r["v"] in ("PL", "PR", "OS", "UP", "LO", "EL")) + (r["e"] in ("la", "su", "pl", "co", "an")) + (r["h"] != "W") + any(w in r["pose"] for w in ("hand", "phone", "selfie", "crossed", "waving", "coffee", "mug", "stretch")) + (r["l"] in ("ev", "fl", "bl", "mx")); return "Hard" if s >= 4 or r["n"] in PILOT else "Medium" if s >= 2 else "Easy"
CAND = dict(Easy=3, Medium=4, Hard=6)
def refs(r):
    body = dict(FR="master_front", QL="master_three_quarter", QR="master_three_quarter", PL="master_side", PR="master_side", RE="master_back", OS="master_back", LO="master_front", EL="master_front", SE="master_front", UP="master_front", DN="master_front")[r["v"]]
    ang = dict(QL="Anchor A2, left three-quarter head", QR="Anchor A3, right three-quarter head", PL="Anchor A4, left profile head", PR="Anchor A5, right profile head", OS="Anchor A2 or A3 by side", RE="None, face hidden").get(r["v"], "None, front reference is enough"); teeth = "; anchor A1, open smile" if r["e"] in ("la", "su", "co") else ""
    return HREF[r["h"]], ("Body not visible" if r["f"] in ("CU", "HS") else body), ang + teeth
def caption(r):
    f = dict(CU="close-up portrait", HS="head-and-shoulders photo", WU="waist-up photo", TQ="knees-up photo", FB="full-body photo")[r["f"]]; v = dict(FR="seen from the front", QL="with her head turned to show her left side in three-quarter view", QR="with her head turned to show her right side in three-quarter view", PL="in left profile", PR="in right profile", EL="seen from slightly above", LO="seen from slightly below", OS="seen from behind, looking back over her shoulder", RE="seen from behind", SE="in a selfie view", UP="with her chin raised", DN="with her head lowered")[r["v"]]
    e = dict(ne="a neutral expression", sm="a soft closed-mouth smile", la="an open laugh", se="a serious, confident look", pl="a playful wink", su="a surprised look with raised brows", sh="a shy look, eyes lowered", co="lips parted in conversation", th="a thoughtful look", sa="a sad look", an="an annoyed frown", nv="")[r["e"]]; e = "a playful smile" if r["n"] in (10, 32) else e
    li = dict(wd="soft window daylight", ds="direct sunlight", gh="golden-hour sunlight", oc="overcast daylight", wi="warm indoor light", ci="cool indoor light", ev="evening light", fl="smartphone flash", sd="soft side light", bl="backlight", ps="partial shade", mx="mixed indoor light and daylight")[r["l"]]
    pl = dict(Bedroom="in a bedroom", Kitchen="in a kitchen", Hotel="at a hotel", Beach="on a beach", Park="in a park", Gym="in a gym", Restaurant="in a restaurant", Nightlife="in a night-time bar").get(r["env"], dict([("Neutral studio", "against a plain studio backdrop"), ("Living room", "in a living room"), ("City street", "on a city street"), ("Coffee shop", "in a coffee shop"), ("Swimming pool", "by a swimming pool")]).get(r["env"]))
    return ", ".join(x for x in (f"Q1r4V4l3n, {f}", v, HCAP[r["h"]].replace(", forehead bare", "").replace(" and curtain bangs", "") if r["v"] == "RE" else HCAP[r["h"]], e, r["pose"], "wearing " + ("" if r["out"].split()[1:2] and r["out"].split()[1] in ("leggings", "jeans") or r["out"].startswith("sage") else "an " if r["out"][0] in "aeio" else "a ") + r["out"], li + " " + pl) if x) + "."
def core():
    """40 rows that keep every planned share as close as possible; pilot rows always included"""
    rnd = random.Random(7); must = set(PILOT) | {1, 23}; ks = ("h", "f", "c", "e", "v", "l", "env"); tot = {k: Counter(r[k] for r in rows) for k in ks}
    def cost(s): return sum((sum(1 for r in rows if r["n"] in s and r[k] == x) - n * 2 / 3) ** 2 / n for k in ks for x, n in tot[k].items())
    best = must | set(rnd.sample([r["n"] for r in rows if r["n"] not in must], 40 - len(must))); bc = cost(best)
    for _ in range(6000):
        a = rnd.choice(sorted(best - must)); b = rnd.choice([r["n"] for r in rows if r["n"] not in best]); t = best - {a} | {b}; c = cost(t)
        if c < bc: best, bc = t, c
    return best

def book(out):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = Workbook(); grey = PatternFill("solid", fgColor="F3F3F3"); C = core()
    def sheet(name, head, body, widths, first=False):
        w = wb.active if first else wb.create_sheet(); w.title = name; w.append(head); [w.append(b) for b in body]
        for c in w[1]: c.fill = grey; c.font = Font(bold=True); c.alignment = Alignment(wrap_text=True, vertical="top")
        for i, x in enumerate(widths): w.column_dimensions[chr(65 + i)].width = x
        for row in w.iter_rows(min_row=2):
            for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
        w.freeze_panes = "B2"; w.auto_filter.ref = w.dimensions; return w
    head = ["Image ID", "Stage", "Hairstyle", "Framing", "Camera angle", "Expression", "Pose and gesture", "Clothing", "Clothing group", "Environment", "Lighting", "Difficulty", "Candidates", "Hair and face reference", "Body reference", "Angle anchor (new, to be made)", "Provenance", "Draft caption (rewritten from the real image)", "Decision"]; B = []
    for r in rows:
        h, b, a = refs(r); B.append([f"QV2-{r['n']:03d}", "1 Pilot" if r["n"] in PILOT else "2 Core" if r["n"] in C else "3 Extended", HAIR[r["h"]], FR[r["f"]], VW[r["v"]], EX[r["e"]], r["pose"].capitalize(), r["out"].capitalize(), CL[r["c"]], r["env"], LI[r["l"]], difficulty(r), CAND[difficulty(r)], h, b, a, "Klein 4B plus Krea 2 only; no Klein 9B or V1 input", caption(r), "Planned"])
    w = sheet("Dataset plan", head, B, [11, 12, 20, 19, 19, 20, 30, 28, 20, 17, 23, 11, 12, 28, 23, 34, 28, 60, 12], True); dv = DataValidation(type="list", formula1='"Planned,Approved,Held,Rejected"'); w.add_data_validation(dv); dv.add("S2:S61")
    why = {("e", "ne"): "Three rear views have no visible face; they are taken from neutral, the largest group", ("e", "nv"): "Marked not visible, as you asked"}; Bal = []
    for k, col, nm, lab in (("h", "C", "Hairstyle", HAIR), ("f", "D", "Framing", FR), ("v", "E", "Camera angle", VW), ("e", "F", "Expression", EX), ("c", "I", "Clothing group", CL), ("l", "K", "Lighting", LI)):
        for x, t in lab.items():
            n = len(Bal) + 2; Bal.append([nm, t, WANT[k][x] if k in WANT else None, f"=COUNTIF('Dataset plan'!{col}$2:{col}$61,B{n})", f"=COUNTIFS('Dataset plan'!{col}$2:{col}$61,B{n},'Dataset plan'!B$2:B$61,\"<>3 Extended\")", why.get((k, x), "No number given" if k not in WANT else "As requested")])
    for t in sorted({r["env"] for r in rows}): n = len(Bal) + 2; Bal.append(["Environment", t, None, f"=COUNTIF('Dataset plan'!J$2:J$61,B{n})", f"=COUNTIFS('Dataset plan'!J$2:J$61,B{n},'Dataset plan'!B$2:B$61,\"<>3 Extended\")", "No number given"])
    sheet("Balance check", ["Attribute", "Value", "Your number", "Planned, all 60", "Pilot and core, 40", "Note"], Bal, [16, 30, 13, 16, 18, 60])
    sheet("Pilot", ["Image ID", "What it tests", "Hairstyle", "Framing", "Camera angle", "Candidates"], [[f"QV2-{n:03d}", t, HAIR[r["h"]], FR[r["f"]], VW[r["v"]], CAND["Hard"]] for n, t in PILOT.items() for r in rows if r["n"] == n], [11, 60, 20, 19, 19, 12])
    sheet("References", ["Reference", "Role", "Origin", "Use as model input?", "Note"], [
        ["Hairstyle references 1 to 5 (approved)", "Face, forehead, hairline and hair for every image", "Krea 2, Klein 4B", "Yes", "Never copied into the dataset as they are; all share the same face pixels"],
        ["V2 front master", "Body, front view", "Krea 2, Klein 4B", "Yes", "Best evidence for identity: same face as C5"], ["V2 side, three-quarter and back masters", "Body shape at each angle", "Krea 2, Klein 4B", "Yes, body only", "Heads on the side and three-quarter masters are weaker than Candidate 2"],
        ["C5", "Your visual target when judging each image", "Krea 2, body edited with Klein 9B", "No, comparison only", "The face is the same as in the front master, so nothing is lost by using the master"], ["Side and three-quarter Candidate 2", "Visual comparison only until the licence is settled", "Contains V1 image pixels, Klein 9B", "No", "Flagged: licence review pending; also mirrored from V1"],
        ["Anchor A1: open smile", "Fixes one set of teeth for laughs and speech", "To be made with Klein 4B", "Yes, after your approval", "C5 has a closed mouth, so her teeth have never been defined"], ["Anchors A2 and A3: left and right three-quarter heads", "Fix the face at an angle", "To be made with Klein 4B", "Yes, after your approval", "Not mirrored copies"],
        ["Anchors A4 and A5: left and right profile heads", "Fix nose, chin and ear in profile", "To be made with Klein 4B", "Yes, after your approval", "C5 has no profile, so this is a design choice you make once"]], [38, 40, 30, 26, 55])
    v1 = [("qira_16", "Frontal, neutral", "Strongest likeness", "Reserve"), ("qira_17", "Frontal, outdoors", "Strong likeness, overcast light", "Reserve"), ("qira_19", "Three-quarter, calm", "Strong likeness, clean skin", "Reserve"), ("qira_08", "Three-quarter, black turtleneck", "Good angle", "Reserve"), ("qira_33", "Sad close-up", "Strong likeness", "Reserve"), ("qira_10", "Three-quarter smile", "Usable, similar to others", "Compare only"), ("qira_18", "Right profile", "Nose shape was invented by the model", "Compare only"), ("qira_25", "Looking up", "Useful angle, not checkable against C5", "Compare only"), ("qira_07", "Eyes closed", "No eye information, repeats the qira_16 framing", "Compare only"), ("Other 27 images", "Waist-up and full body", "Show the old V1 body and would teach both shapes", "Do not use")]
    sheet("V1 reuse", ["V1 image", "Content", "Technical view", "Recommendation", "Licence"], [[*x, "Klein 9B output, review pending"] for x in v1], [18, 32, 48, 18, 34])
    w = wb.create_sheet("Budget"); L = [["Input", "Low", "Expected", "High", "Basis"], ["Anchor candidates", 30, 40, 60, "5 anchors, about 8 tries each"], ["Dataset candidates", "=ROUND(C3*0.75,0)", "=SUM('Dataset plan'!M2:M61)", "=ROUND(C3*1.5,0)", "Sum of the plan's candidate column"], ["Extra tries for failed scenes", 30, 70, 130, "V1 kept 44% at first review; Klein 4B is unproven here"], ["Seconds per candidate", 12, 20, 35, "Measured: 4.5 to 7 s per single pass; two passes plus loading and saving assumed"], ["GPU price, USD per hour", 0.227, 0.227, 0.227, "Current instance"], ["Review and waiting, hours", 3, 6, 12, "GPU stays billed while you review unless it is stopped"], [None] * 5, ["Result", "Low", "Expected", "High", "Meaning"], ["Total candidates", *[f"={c}2+{c}3+{c}4" for c in "BCD"], "All images generated"], ["Generation hours", *[f"={c}10*{c}5/3600" for c in "BCD"], "GPU working"], ["Cost of generation, USD", *[f"={c}11*{c}6" for c in "BCD"], "GPU working"], ["Cost including waiting, USD", *[f"=({c}11+{c}7)*{c}6" for c in "BCD"], "What you would probably pay"], ["Acceptance rate needed for 60", *[f"=60/({c}3+{c}4)" for c in "BCD"], "Compare with 44% for V1"], ["Cost of leaving the GPU on, USD per day", *[f"={c}6*24" for c in "BCD"], "Current instance, idle or not"]]
    [w.append(x) for x in L]
    for n in (1, 9):
        for c in w[n]: c.fill = grey; c.font = Font(bold=True)
    for i, x in enumerate([40, 11, 11, 11, 75]): w.column_dimensions[chr(65 + i)].width = x
    for n in (12, 13, 15):
        for c in w[n][1:4]: c.number_format = "$0.00"
    for c in w[11][1:4]: c.number_format = "0.0"
    for c in w[14][1:4]: c.number_format = "0%"
    sheet("Validation", ["Test", "What is compared", "Images per model", "V2 passes if"], [
        ["1 Identity", "8 new scenes, 5 hairstyles mixed, 3 seeds each, none used in training", 24, "Recognised as the same woman as C5 in at least 80%, and not below V1 on wavy hair"], ["2 Hairstyle", "5 hairstyles, same prompt and seeds, 3 seeds each", 15, "Requested hairstyle shown in at least 80%, no bangs on tied-back or straight hair (V1 failed straight hair)"], ["3 Expression", "The six short prompts already used for V1, same seeds", 6, "At least 4 of 6, the V1 result; the eye roll is a known base-model limit"], ["4 Body", "Fixed bikini pose, front, side and rear, 3 seeds each, no body words in the prompt", 9, "Bust-to-waist and hip-to-waist ratios within 5% of the V2 masters"], ["5 Skin and age", "Close-ups from test 1 beside C5", "Reused", "Looks about 25; no added freckles or lines"], ["6 Leakage", "A blonde woman without the trigger word, 3 seeds; a scene with two women", 6, "The other woman does not get Qira's face (V1 failed this)"], ["7 Memorising", "Closest training image for each output", "Reused", "No output copies a training pose, outfit and background together"]], [16, 62, 16, 70])
    wb.save(out)
if __name__ == "__main__":
    bad = check(); C = core(); D = Counter(difficulty(r) for r in rows); print("core", len(C), D, "candidates", sum(CAND[k] * v for k, v in D.items()), "mismatches", bad); assert not bad; book(sys.argv[1]); json.dump([dict(id=f"QV2-{r['n']:03d}", **{k: v for k, v in r.items() if k != "n"}, difficulty=difficulty(r), candidates=CAND[difficulty(r)], stage="pilot" if r["n"] in PILOT else "core" if r["n"] in C else "extended") for r in rows], open("configs/v2_dataset_plan.json", "w"), indent=0)
