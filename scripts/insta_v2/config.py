#!/usr/bin/env python3
"""Qira V2, first Instagram test: 10 carousels x 3 photos. Hair, outfit and place + light are word for word the same inside a carousel; only the shot text and seed change.
No body words on purpose (tests what V2 learned). Failure rules fixed before generating."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[2]; W = "Q1r4V4l3n, a 25-year-old woman"; END = "Casual unedited smartphone photo, everything in focus, natural skin texture, realistic shadows, slightly imperfect framing."
C = [
("01_malibu_beach", "Malibu beach morning", "long wavy hair worn loose with curtain bangs", "a white ribbed bikini and an open pale blue linen shirt", "On a wide sandy Malibu beach with brown bluffs and gentle surf behind her, soft early morning sun, clear sky", [
 ("full", "Full-length photo from a few metres away: she walks barefoot along the wet sand toward the camera, looking down at the water with a small smile, one hand holding the shirt."),
 ("selfie", "Arm's-length selfie, head and shoulders, slightly tilted: she squints into the sun and grins with her teeth showing, wind in her hair."),
 ("candid", "Candid shot from the side: she sits on the sand with her knees up and arms around them, looking out at the ocean, relaxed and thoughtful.")]),
("02_nyc_street", "NYC street fashion", "long sleek straight hair with a center part, no bangs and her forehead bare", "a camel wool coat over a white t-shirt, straight blue jeans and black ankle boots", "On a SoHo street in New York with cast-iron buildings, fire escapes and parked cars behind her, bright overcast daylight", [
 ("full", "Full-length photo from across the crosswalk: she strides toward the camera mid-step, hands in her coat pockets, confident look past the camera."),
 ("close", "Close-up from slightly below eye level: she turns her head to the camera with a sly closed-mouth smile, one hand tucking hair behind her ear."),
 ("candid", "Three-quarter length candid: she leans against a brick wall with one foot up behind her, laughing at something off to the side.")]),
("03_hotel_breakfast", "Luxury hotel breakfast", "hair up in a messy bun with curtain bangs and a few loose strands", "an ivory silk robe over a matching camisole", "In a bright luxury hotel suite with tall windows, cream curtains and a white-clothed breakfast table with croissants, fruit and coffee, soft morning window light", [
 ("medium", "Waist-up photo from across the table: she holds a coffee cup in both hands and smiles softly at the camera."),
 ("candid", "Candid from the side: she tears a croissant and laughs with her eyes almost closed, elbows on the table."),
 ("full", "Full-length photo from the other end of the room: she stands barefoot by the window, holding the curtain open and looking outside.")]),
("04_miami_pool", "Miami pool afternoon", "soaking wet hair slicked straight back, no bangs and her forehead bare", "an emerald green one-piece swimsuit and thin gold hoop earrings", "At a turquoise hotel pool in Miami with palm trees, white loungers and pale stone tiles, strong afternoon sun with hard shadows", [
 ("full", "Full-length photo: she stands barefoot on the pool edge, water dripping, one hand on her hip, looking straight at the camera with a relaxed half-smile."),
 ("medium", "She is in the pool with her arms folded on the edge and chin on her hands, looking up at the camera, wet skin, calm expression."),
 ("selfie", "Arm's-length selfie from slightly above, sitting on a lounger: she blows a playful kiss, one eye half closed against the sun.")]),
("05_outdoor_fitness", "Outdoor fitness session", "hair pulled back in a high ponytail, no bangs and her forehead bare", "a black sports bra, black high-waisted leggings and white running shoes", "In a green city park with a running path, trees and a wooden bench, clear morning light", [
 ("full", "Full-length photo from the side: she stretches one leg on the bench, leaning forward with both hands toward her foot, focused."),
 ("close", "Close-up just after a run: slightly flushed and sweaty, catching her breath with parted lips, looking at the camera."),
 ("candid", "Full-length candid: she jogs along the path toward the camera mid-stride, arms bent, ponytail swinging, small smile.")]),
("06_paris_cafe", "Paris cafe", "long wavy hair worn loose with curtain bangs", "a navy striped knit top, a beige trench coat and dark jeans", "At a small round table on a Paris cafe terrace with woven chairs and pale stone Haussmann buildings behind her, soft cloudy daylight", [
 ("medium", "Waist-up photo: she rests her cheek on one hand and looks at the camera with a soft closed-mouth smile, an espresso in front of her."),
 ("candid", "Candid from the next table: she looks away down the street in profile, lifting the cup to her lips."),
 ("full", "Full-length photo from the pavement: she sits sideways on the chair with her legs crossed, laughing, whole outfit and shoes in view.")]),
("07_restaurant_date", "Evening restaurant date", "long sleek straight hair with soft curtain bangs", "a burgundy satin slip dress and small gold earrings", "In a cosy evening restaurant with dark wood, brass lamps, candles and other tables behind her, warm low light", [
 ("medium", "Waist-up photo taken from across the table: she leans forward on her elbows with a wine glass near her chin and a playful smirk."),
 ("close", "Close-up lit by the candle: she looks down and smiles shyly, one hand on her neck."),
 ("full", "Full-length photo: she stands beside the table with one hand on the chair back, looking over at the camera with a warm smile, heels in view.")]),
("08_apartment_morning", "Sunny apartment morning", "long loose waves, slightly tousled, with curtain bangs", "an oversized white cotton shirt and gray lounge shorts", "In a lived-in apartment with a linen bed, plants, books and wooden floors, bright sun through the window casting stripes of light", [
 ("selfie", "Arm's-length selfie lying back on the pillow: sleepy eyes, soft closed-mouth smile, hair spread on the pillow."),
 ("candid", "Candid full-length: she sits cross-legged on the bed with a mug, laughing at someone beside the camera."),
 ("medium", "Waist-up photo from behind and to the side: she stands at the window stretching her arms above her head, eyes closed, face in profile.")]),
("09_coastal_road_trip", "Coastal road trip", "hair tied back in a low ponytail with curtain bangs", "a faded denim jacket over a white tank top and beige shorts", "Beside a cream vintage convertible at a clifftop viewpoint on the Pacific coast road, ocean and winding road behind her, golden late afternoon sun", [
 ("full", "Full-length photo: she sits on the car's front fender with her sneakers crossed, leaning back on her hands and smiling at the camera."),
 ("selfie", "Selfie from the driver's seat, arm extended: big open-mouth laugh, sunlight across her face, ocean behind her."),
 ("candid", "Candid from behind and to the side: she leans on the open car door looking out to sea, hair and jacket moving in the wind, face in three-quarter view.")]),
("10_rooftop_night", "Luxury rooftop at night", "hair up in a messy bun, no bangs and her forehead bare, a few loose strands at her neck", "a black satin midi dress with thin straps and gold drop earrings", "On a luxury rooftop terrace at night with a glass railing, low lounge sofas, string lights and a glittering city skyline behind her, night light", [
 ("full", "Full-length photo with direct phone flash: she leans back against the railing, one ankle crossed, looking at the camera with a confident smile."),
 ("close", "Close-up with direct phone flash: she glances sideways with a raised eyebrow and an amused smirk."),
 ("candid", "Candid three-quarter length: she sits on the sofa holding a cocktail, turned away toward the skyline, laughing, face in three-quarter view.")])]
J = []
for n, (slug, title, hair, outfit, place, shots) in enumerate(C, 1):
    for k, (kind, t) in enumerate(shots, 1): J.append(dict(id=f"C{n:02d}_{k}", post=n, slug=slug, shot=k, kind=kind, seed=510000 + n * 100 + k, strength=.8, prompt=f"{W} with {hair}, wearing {outfit}. {t} {place}. {END}"))
assert len(J) == 30 and len({j["seed"] for j in J}) == 30 and all(j["prompt"].startswith(W) and j["prompt"].count("Q1r4V4l3n") == 1 for j in J)
json.dump(dict(name="Qira V2 Instagram test 1", lora="qira/Q1r4V4l3n_krea2_v2_000001500.safetensors", strength=.8, style_lora=None, model="krea2_turbo_fp8_scaled.safetensors", steps=8, cfg=1, sampler="er_sde", scheduler="simple", grain=.02, size=[1024, 1280], budget=60,
    retry_rule="One retry with seed + 50 and the same prompt, only for an obvious failure: clearly another person or gender; wrong hairstyle or bangs; missing or wrong main garment; broken anatomy; the asked shot type missing (full-length without the feet, selfie that is not one); a second Qira. Weak likeness, small lettering or a missed expression are reported, not retried.",
    posts=[dict(n=i, slug=c[0], title=c[1], hair=c[2], outfit=c[3], place_light=c[4]) for i, c in enumerate(C, 1)], images=J), open(R / "configs/insta_v2_test1.json", "w"), indent=1); print("CONFIG_OK 30, words", min(len(j["prompt"].split()) for j in J), "to", max(len(j["prompt"].split()) for j in J))
