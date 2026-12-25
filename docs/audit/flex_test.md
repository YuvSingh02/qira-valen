# LoRA flexibility test (2026-12-25)

12 images, one attempt each: 6 scenarios x character strength 0.80 / 0.96, same seed inside a pair. **2 of 12 meet the brief** (expression and hairstyle both at least 7): Pilates at both strengths. **Gate: owner review. No retraining done.**

Scores are one reviewer's visual judgement (Claude), every image viewed at full resolution, one seed per scenario.

| Image | Strength | Identity | Expression | Hair | Age | Body | Phone look | Anatomy / background | Instagram use | Brief met |
|---|---|---|---|---|---|---|---|---|---|---|
| 01_beach_wink | 0.80 | 7 | 6 | 8 | 9 | 8 | 9 | 8 | 8 | FAIL |
| 01_beach_wink | 0.96 | 8 | 3 | 7 | 8 | 8 | 9 | 8 | 7 | FAIL |
| 02_soho_smirk | 0.80 | 7 | 2 | 5 | 8 | 8 | 8 | 8 | 7 | FAIL |
| 02_soho_smirk | 0.96 | 8 | 4 | 4 | 7 | 8 | 8 | 8 | 7 | FAIL |
| 03_restaurant_surprise | 0.80 | 8 | 1 | 8 | 8 | 7 | 8 | 7 | 6 | FAIL |
| 03_restaurant_surprise | 0.96 | 8 | 1 | 8 | 7 | 7 | 8 | 7 | 6 | FAIL |
| 04_morning_shy | 0.80 | 8 | 2 | 8 | 7 | 7 | 9 | 8 | 6 | FAIL |
| 04_morning_shy | 0.96 | 8 | 2 | 5 | 6 | 7 | 9 | 8 | 5 | FAIL |
| 05_pilates_talk | 0.80 | 6 | 8 | 9 | 8 | 7 | 9 | 8 | 9 | PASS |
| 05_pilates_talk | 0.96 | 7 | 7 | 9 | 7 | 7 | 9 | 8 | 8 | PASS |
| 06_club_eyeroll | 0.80 | 8 | 2 | 4 | 8 | 8 | 8 | 8 | 6 | FAIL |
| 06_club_eyeroll | 0.96 | 8 | 2 | 3 | 7 | 8 | 8 | 5 | 4 | FAIL |
| **Mean** | **0.80** | **7.3** | **3.5** | **7.0** | **8.0** | **7.5** | **8.5** | **7.8** | **7.0** | |
| **Mean** | **0.96** | **7.8** | **3.2** | **6.0** | **7.0** | **7.5** | **8.5** | **7.3** | **6.2** | |

## Notes
- **01:** 0.80 half-closes one eye, a squint more than a wink; asymmetric smile achieved. 0.96: both eyes open, no wink. Wet, swept-back hair achieved, still with waves. Without bangs the face reads less like C5, most at 0.80. The high angle puts much of the frame on the chest.
- **02:** 0.80: neutral mouth. 0.96: faint smile in one corner. No raised eyebrow in either. Bangs and waves remain; only partly straightened. Composition gives much of the frame to the rear view.
- **03:** no surprise at all: level brows, closed lips, calm stare. Bun and loose strands achieved, bangs remain. She holds a glass with both hands instead of pausing one.
- **04:** looks straight at the camera without a smile. 0.80: real messy bun; 0.96: half-up, most hair down. Hand at her hair achieved. Looks over 30 at 0.96.
- **05:** speaking mouth, gaze at a friend, open hand and high ponytail all achieved; eyebrows only mildly expressive. The friend is inside the frame. Identity weaker without bangs.
- **06:** no eye roll, eyes on the camera, lips merely closed. Hair wavy, not tucked. 0.96: a screen shows large letters "Q1e", part of the trigger word. Several background women have similar dark hair.

## What the pattern suggests
**Update: the control test (`flex_control.md`) shows the long prompts, not the LoRA, explain most expression failures.**

- **Strength does not fix it:** expression 3.5 vs 3.2; hair 7.0 vs 6.0. 0.80 follows hair and age better, 0.96 holds identity better.
- **Consistent with the training data:** the 36 images have one wink and no surprise, eye roll, shy or smirk image (the surprise candidates were held for poor quality), and hairstyle was deliberately left out of the captions, which would tie waves and bangs to the trigger.
- **Not proven:** there was no control without the character LoRA, so the base model, 8 steps, CFG 1, or my prompts (about 200 words each) may also be responsible. F05 also failed an air kiss and closed eyes on reference 05.

## What was run
Krea 2 Turbo FP8, checkpoint 1500, Elusarca 0.60, 8 steps, CFG 1, er_sde/simple, grain 0.02, 1024 x 1280, seeds 130101-130601. Prompts: `configs/flex_test.json`. Proof: only prompt, seed, strength and name differ. 12 loads with 256 patches, 0 unloaded keys, 0 out-of-memory errors, 183 s of generation (about USD 0.01 at USD 0.227/h).

Backup: private HF `evaluation/flex_test/`, 63 files verified, 0 bad. Checksums: `configs/flex_test_images.sha256`.
