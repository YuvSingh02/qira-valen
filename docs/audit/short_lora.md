# Short prompts with the Qira LoRA (2026-12-25)

12 images, one attempt each: the six short prompts of `flex_control.md` with only the trigger added, at 0.80 and 0.96, same seeds and settings. **0.80 meets the brief in 4 of 6 scenarios, 0.96 in 1 of 6. Gate: owner review.**

One reviewer's visual judgement (Claude), 0-10, one seed. Brief met = expression and hairstyle both at least 7.

| Scenario | Strength | Identity | Expression | Hairstyle | Body | Realism | Brief met |
|---|---|---|---|---|---|---|---|
| 01_beach_wink | 0.80 | 8 | 8 | 8 | 8 | 9 | PASS |
| 01_beach_wink | 0.96 | 9 | 8 | 4 | 8 | 9 | FAIL |
| 02_soho_smirk | 0.80 | 8 | 6 | 3 | 8 | 8 | FAIL |
| 02_soho_smirk | 0.96 | 9 | 5 | 2 | 8 | 8 | FAIL |
| 03_restaurant_surprise | 0.80 | 7 | 8 | 8 | 7 | 8 | PASS |
| 03_restaurant_surprise | 0.96 | 8 | 7 | 8 | 7 | 8 | PASS |
| 04_morning_shy | 0.80 | 8 | 9 | 8 | 7 | 9 | PASS |
| 04_morning_shy | 0.96 | 8 | 9 | 4 | 7 | 9 | FAIL |
| 05_pilates_talk | 0.80 | 7 | 9 | 9 | 7 | 8 | PASS |
| 05_pilates_talk | 0.96 | 8 | 8 | 5 | 7 | 8 | FAIL |
| 06_club_eyeroll | 0.80 | 7 | 1 | 6 | 7 | 7 | FAIL |
| 06_club_eyeroll | 0.96 | 7 | 1 | 5 | 7 | 7 | FAIL |
| **Mean** | **0.80** | **7.5** | **6.8** | **7.0** | **7.3** | **8.2** | **4 of 6** |
| **Mean** | **0.96** | **8.2** | **6.3** | **4.7** | **7.3** | **8.2** | **1 of 6** |

## All variations: mean expression / hairstyle, scenarios met
| Variation | Expression | Hairstyle | Met |
|---|---|---|---|
| Long prompt, LoRA 0.80 | 3.5 | 7.0 | 1 of 6 |
| Long prompt, LoRA 0.96 | 3.2 | 6.0 | 1 of 6 |
| Long prompt, no LoRA | 3.8 | 8.7 | 1 of 6 |
| Short prompt, no LoRA | 6.5 | 9.2 | 4 of 6 |
| **Short prompt, LoRA 0.80** | **6.8** | **7.0** | **4 of 6** |
| Short prompt, LoRA 0.96 | 6.3 | 4.7 | 1 of 6 |

Long-prompt means for identity / body / realism: 0.80 7.3 / 7.5 / 8.5; 0.96 7.8 / 7.5 / 8.5.

## Notes
- **Expression:** wink, surprise, shy smile and speaking all work with the LoRA. 02 is a real smirk at 0.80, but no raised eyebrow. 06 is a blank stare: the eye roll has now failed in all six variations, also without the LoRA.
- **Hairstyle:** 0.80 follows wet, bun and ponytail; bangs stay in the bun shots. 0.96 brings back loose waves and bangs in 01, 02, 04 and 05. Straight hair fails at both strengths.
- **Identity:** better at 0.96; at 0.80 weakest where the forehead is bare (05, 06).
- **Body:** plausible and consistent, but only partly visible in most frames, so this is weak evidence. The short prompts hold no body wording.
- **Missed action:** in 04 she does not brush the strand from her face at either strength.
- **Background:** the friend in 05 has Qira-like hair and bangs, strongest at 0.96; small logo-like mark on the leggings in 05 at 0.80.

## Recommendation
Use short prompts (40-60 words) at 0.80 when expression or hairstyle matters. Retraining is not needed for expressions. It remains useful for straight hair, for weaker identity without bangs, and for body shape. The eye roll is not something this LoRA prevents.

## Run
Proof: every sent job equals its long-prompt twin except prompt and file name. 12 loads with 256 patches, 0 unloaded keys, 0 out-of-memory errors, 178 s (about USD 0.01). Prompts: `configs/short_lora.json`. Backup: private HF `evaluation/short_lora/`, 63 files verified, 0 bad. Checksums: `configs/short_lora_images.sha256`.
