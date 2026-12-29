#!/usr/bin/env python3
"""Writes configs/v1_vs_v2_eval.json: 88 jobs = 44 pairs. A pair = same prompt, seed, strength, everything; only the LoRA file differs."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[2]; T = "Q1r4V4l3n"; W = f"{T}, a 25-year-old woman"; S1, S2 = 410711, 410712; J = []
def add(i, cat, tests, prompt, jobs): J.extend(dict(id=i, category=cat, tests=tests, prompt=prompt, seed=s, strength=w) for s, w in jobs)
B = [(S1, .8), (S2, .8)]
x = "close-up portrait, calm neutral expression, navy blue crew-neck sweater, bookshop shelves blurred behind, soft daylight, realistic photograph"
add("01_trigger_alone", "trigger", "trigger only: no 'woman', no hair", f"{T}, {x}", B); add("02_trigger_woman", "trigger", "same prompt plus 'a 25-year-old woman'", f"{W}, {x}", B)
h = lambda t: f"{W}, medium close-up, soft closed-mouth smile, {t}, emerald green blazer, hotel lobby blurred behind her, realistic photograph"
F, N = "full bangs across her forehead", "no bangs and her forehead bare"
for i, t, j in (("03_wavy_bangs", "long wavy hair worn loose with curtain bangs", B[:1]), ("04_wavy_nobangs", f"long wavy hair worn loose with a center part, {N}", B[:1]),
    ("05_straight_bangs", f"long sleek straight hair with {F}", B[:1]), ("06_straight_nobangs", f"long sleek straight hair with a center part, {N}", B),
    ("07_ponytail_bangs", f"hair tied up in a high ponytail with {F}", B[:1]), ("08_ponytail_nobangs", f"hair pulled back in a high ponytail, {N}", B),
    ("09_bun_bangs", "hair up in a messy bun with curtain bangs", B[:1]), ("10_bun_nobangs", f"hair up in a messy bun, {N}", B),
    ("11_wet_bangs", "soaking wet hair with wet bangs across her forehead", B[:1]), ("12_wet_nobangs", f"soaking wet hair slicked straight back, {N}", B)): add(i, "hair", t, h(t), j)
C = "wavy hair with curtain bangs"
add("13_laugh", "expression_angle", "open-mouth laugh", f"{W} laughing with her mouth open, medium close-up, {C}, orange scarf, flower market behind her, overcast light, realistic photograph", B)
add("14_worried", "expression_angle", "worried", f"{W} with a worried expression, brows drawn together, medium close-up, {C}, gray wool coat, train window beside her, dim evening light, realistic photograph", B)
add("15_three_quarter", "expression_angle", "three-quarter view facing right", f"{W}, three-quarter view facing right, looking away from the camera, {C}, burgundy cardigan, library shelves behind her, warm lamp light, realistic photograph", B)
add("16_profile", "expression_angle", "true side profile facing left", f"{W}, side profile facing left, head and shoulders, wavy hair blown back from her face, cream knit sweater, wooden pier and gray sea behind her, cloudy light, realistic photograph", B)
D = [(S1, .8), (S2, .8), (S1, .96)]
add("17_body_front", "body", "front, no body words", f"{W}, standing, full body, facing the camera, plain black one-piece swimsuit, arms relaxed, sandstone terrace, late afternoon sun, realistic photograph", D)
add("18_body_side", "body", "side, no body words", f"{W}, standing, seen from the side, head to knees, plain white two-piece swimsuit, empty indoor pool hall behind her, even light, realistic photograph", D)
add("19_body_dress", "body", "walking, clothed", f"{W} walking toward the camera, full body, fitted dark green knit dress and ankle boots, cobbled old town street, overcast light, realistic photograph", D)
add("20_body_back", "body", "rear, over the shoulder", f"{W}, seen from behind, head to knees, looking over her shoulder, rust-colored leggings and matching sports top, desert overlook at sunrise, realistic photograph", D)
add("21_night_flash", "flexibility", "night, direct flash", f"{W}, direct-flash phone photo at night, medium shot, amused half-smile, {C}, silver jacket, food truck lights behind her", B[:1])
add("22_colour_leak", "flexibility", "does royal blue appear unasked", f"{W} sitting on a beach towel, medium shot, {C}, swimsuit, dunes behind her, realistic photograph", B)
add("23_leak_older", "leak", "no trigger: older woman", "a 60-year-old woman with short silver hair and round glasses, medium close-up, bakery counter behind her, realistic photograph", B[:1])
add("24_leak_plain", "leak", "no trigger: any woman", "a woman in a purple coat, medium close-up, tram stop behind her, realistic photograph", B[:1])
add("25_leak_friend", "leak", "Qira beside another woman", f"{W} with {C} sitting beside her friend, a freckled woman with short red hair and a yellow raincoat, both smiling at the camera, park bench, realistic photograph", B[:1])
print(len(J), "pairs"); assert len(J) == 44 and all(j["prompt"].count(T) == (j["id"] not in ("23_leak_older", "24_leak_plain")) for j in J)
json.dump(dict(status="approved by the owner 2026-12-29", images=88, loras={"V1": "qira/Q1r4V4l3n_krea2_v1_000001500.safetensors", "V2": "qira/Q1r4V4l3n_krea2_v2_000001500.safetensors"}, model="krea2_turbo_fp8_scaled.safetensors", steps=8, cfg=1, sampler="er_sde", scheduler="simple", grain=0.02, size=[1024, 1280], style_lora=None, pairs=J), open(R / "configs/v1_vs_v2_eval.json", "w"), indent=1)
