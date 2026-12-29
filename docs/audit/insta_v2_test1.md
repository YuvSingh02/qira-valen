# Qira V2: first Instagram test, 10 carousels x 3 (2026-12-29)

**27 of 30 correct on the first attempt; 24 ready to post, 6 to review, 0 rejected.** 33 of the allowed 60 generations used. Nothing published, no training, no face swap or retouching.

Settings: V2 step 1500 at 0.80, Krea 2 Turbo FP8, Mick's Krea 2 workflow as in the V1/V2 evaluation, no style LoRA, 8 steps, cfg 1, er_sde/simple, grain 0.02, 1024 x 1280. Prompts, seeds and failure rules were committed before generating: `configs/insta_v2_test1.json`. No body words were used, on purpose. Verdicts: `insta_v2_test1_qc.json`.

| Measure | Result |
|---|---|
| First attempt without an obvious failure | 27 of 30 (90%) |
| Retries | 3 made, none fixed the fault: the same framing came back, so the cause is the prompt, not the seed |
| Ready / review / reject | 24 / 6 / 0 |
| Complete carousels ready | 01, 03, 06, 08 (4 of 10); six more need one photo replaced |
| Hairstyle and bangs as asked | 30 of 30 |
| Main outfit kept in the carousel | 10 of 10 |
| Hands, feet, faces | no broken anatomy found |
| Sent jobs checked; LoRA loads | 33 of 33; 256 patches each, 0 not loaded |

## Face

- 23 front-facing first attempts: mean distance to the V2 master 0.450 (C5 master 0.449; lower is closer).
- **With bangs 0.426 (12 photos), without bangs 0.476 (11).** The eye agrees: 01, 03, 06, 07, 08, 09 read as Qira; 02, 04, 05, 10 read as a close relative in some photos, most in 04_2, 05_3, 10_2.
- Turned faces cannot be measured this way; profiles look consistent.
- Age reads about 26 to 32, oldest in hard sun (04_3).

## Body

Consistent hourglass with clear waist and hips in 01, 04, 05. Bust still smaller than the approved master in front views. By eye only.

## Continuity slips

01: linen shirt far longer in photo 1. 06: jeans blue in 1, black in 2 and 3. 08: room laid out differently. 09: three different cars. 10: sofa layout changes. Light and place match in all ten.

## Not as asked

- Close-ups come out too wide (02_2, 05_2); full-length cuts the feet when long clothes are described (07_3, 10_1). Naming trousers or shoes in the prompt pulls the camera back.
- 01_2 has no toothy grin; 04_2 chin not on her hands.
- 02_1 small unreadable street sign.

## Next time

1. For close-ups leave out trousers and shoes and say "only her face and shoulders in frame". For full length say "wide shot, empty floor visible below her shoes".
2. Prefer bangs. Without them, choose the closest of several photos.
3. Name one exact car, or keep the car out of two of the three photos.

## Time and cost

Generation 7.8 min for 30 plus 0.8 min for 3 retries (12 s per photo, 402 s in total). GPU cost of generation about USD 0.10; whole test from 21:02 to about 21:27 UTC about USD 0.28 at USD 0.662/h.

Private backup: `instagram_v2_test1/`.
