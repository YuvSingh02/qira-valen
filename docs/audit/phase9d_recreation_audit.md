# Phase 9D recreation with Qira: 13 references x checkpoints 1000, 1250, 1500 (2026-12-25)

**39 images, one attempt each, no retries.** RTX 5070 Ti 16 GB, Vast.ai instance 67897633. No training, video or upscaling. **Gate: owner review.**

## Result
**Checkpoint 1500 is narrowly the best.** The three checkpoints are very close here: with the same seed they give nearly the same photo. Pose, camera and expression misses come from the base model and prompts, so changing checkpoint does not fix them.

| Checkpoint | Identity | Apparent age | Remarks |
|---|---|---|---|
| 1000 | 8.0 | about 26-30 | Softest, youngest face in most shots; slightly further from C5 |
| 1250 | 8.5 | about 27-31 | Close to 1500; firmer mouth lines in 04 and 09 |
| **1500** | **8.5** | about 26-30 | Closest to C5; the only one that rendered the requested lipstick in 02 |

Scores are one reviewer's visual judgement (Claude), not a measurement, with one seed per reference. A gap of 0.5 is within what another seed could change.

## Totals: PASS / REVIEW / FAIL
| Criterion | 1000 | 1250 | 1500 |
|---|---|---|---|
| Identity | 10 / 2 / 0 (+1 n/a) | 10 / 2 / 0 (+1 n/a) | 10 / 2 / 0 (+1 n/a) |
| Age | 11 / 1 / 0 (+1 n/a) | 10 / 2 / 0 (+1 n/a) | 12 / 0 / 0 (+1 n/a) |
| Body | 7 / 5 / 0 (+1 n/a) | 7 / 5 / 0 (+1 n/a) | 7 / 5 / 0 (+1 n/a) |
| Clothing | 12 / 1 / 0 | 11 / 2 / 0 | 12 / 1 / 0 |
| Pose | 9 / 2 / 2 | 9 / 2 / 2 | 9 / 2 / 2 |
| Camera | 5 / 5 / 3 | 5 / 5 / 3 | 5 / 5 / 3 |
| Expression | 7 / 5 / 1 | 7 / 5 / 1 | 7 / 5 / 1 |
| Skin | 12 / 1 / 0 | 12 / 1 / 0 | 12 / 1 / 0 |
| Anatomy | 12 / 1 / 0 | 12 / 1 / 0 | 12 / 1 / 0 |

## Per reference (one value = same at all three; otherwise 1000 / 1250 / 1500)
| Ref | Mode | Identity | Age | Body | Clothing | Pose | Camera | Expression | Skin | Anatomy |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | text | PASS | PASS | PASS | PASS / REVIEW / REVIEW | REVIEW | FAIL | PASS | PASS | PASS |
| 02 | text | PASS | PASS | PASS | REVIEW / REVIEW / PASS | FAIL | FAIL | REVIEW | PASS | PASS |
| 03 | pose | REVIEW | PASS | REVIEW | PASS | PASS | PASS | PASS | PASS | PASS |
| 04 | pose | PASS | PASS / REVIEW / PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| 05 | pose | PASS | REVIEW / PASS / PASS | PASS | PASS | PASS | PASS | FAIL | PASS | PASS |
| 06 | pose | REVIEW | PASS | REVIEW | PASS | PASS | PASS | PASS | PASS | REVIEW |
| 07 | text | PASS | PASS | REVIEW | PASS | FAIL | REVIEW | REVIEW | PASS | PASS |
| 08 | pose | PASS | PASS | REVIEW | PASS | PASS | REVIEW | REVIEW | PASS | PASS |
| 09 | pose | PASS | PASS / REVIEW / PASS | PASS | PASS | PASS | REVIEW | REVIEW | REVIEW | PASS |
| 10 | text | PASS | PASS | N/A | PASS | PASS | PASS | PASS | PASS | PASS |
| 11 | pose | PASS | PASS | PASS | PASS | PASS | REVIEW | PASS | PASS | PASS |
| 12 | pose | N/A | N/A | REVIEW | PASS | PASS | FAIL | PASS | PASS | PASS |
| 13 | text | PASS | PASS | PASS | PASS | REVIEW | REVIEW | REVIEW | PASS | PASS |

- **01:** Eye-level front selfie, not the close rotated top-down one. 1000: hand on cheek; 1250 and 1500: hand under chin, but an unrequested hoop earring.
- **02:** Head up, propped on forearms; no cheek on the mat, no ankle hold. Requested red lipstick appears only at 1500.
- **03:** Very close match. Phone upright, not sideways. Hips slimmer than C5. Profile limits the identity check.
- **04:** Lifted knee, stool and phone hand correct; the phone does not hide an eye. Small white flecks on the hoodie at all three.
- **05:** Eyes open, no air kiss, at all three (F05 failed the same way).
- **06:** Overhead view, looking down, both sandals. Left hand does not hold the string; the rear leg looks small.
- **07:** Turned towards the camera, eyes not lowered; no true profile.
- **08:** Frame not tilted, she looks past the camera, lower body cropped by the counter.
- **09:** Sideways glance correct. No pout, no red light, little grain: reads as flash.
- **10:** One arm above the head, as asked (F05 had both). A large 'Q' is printed on the bedding at all three: probably the trigger word leaking.
- **11:** Best overall match. Slightly wider framing; pillar and car move between checkpoints.
- **12:** Much closer than the reference; the wide sky is lost, as with F05. Only a cap-shaded profile is visible.
- **13:** Diagonal, headphones and beach correct; she faces the camera instead of showing her back.

Judged against the reference **after** Phase 9D's approved deviations (04 shorts, 07/12/13 regular bikini cut, 09 opaque top, 10 waist crop and plain bedding, 11 no hand on the body). Reference 02 pose is marked more strictly here than F05's REVIEW.

## Findings
- **Identity holds.** Hazel-green eyes in all 30 images with open, visible eyes; dark waves and curtain bangs throughout. No other person's face appeared.
- **Age is better than in earlier tests** (28-32 at 1500/0.80), but still slightly over 25. The cause is not isolated: the prompt, the Elusarca LoRA and 8 steps all differ from those tests.
- **Skin:** realistic pores and texture. Freckles are stronger than on C5 at all three checkpoints.
- **Body:** hips and upper arms are often slimmer than C5, clearest in 03, 06, 07 and 08. F05's body wording ("naturally feminine proportions and a defined waist") was kept, so C5's fuller hips were not asked for.
- **Pose guidance at 0.40 works for Qira:** pose PASS on all 8 guided shots; the 5 text-only shots have 1 PASS, 2 REVIEW, 2 FAIL per checkpoint.
- **No extra limbs or broken hands seen.** 9 of the 39 images were opened large; the rest were checked at about 400 px plus face crops, so small faults could remain.

## What was run
- Krea 2 Turbo FP8 -> Qira LoRA 0.80 -> Elusarca 0.60 (-> pose LoRA 0.40 on 03, 04, 05, 06, 08, 09, 11, 12); 8 steps, CFG 1, er_sde/simple, ImageAddNoise 0.02; F05's seeds 94001-94013, sizes and approved skeletons.
- **Prompts:** only F05's identity sentence was replaced, plus "curls" -> "waves" in 03, 07, 11, 12, 13. Trigger `Q1r4V4l3n` with "25-year-old woman". Full text: `configs/phase9d_recreation_prompts.json`.
- **Proof:** all 39 submitted jobs were compared with the jobs F05 really sent. Only LoRA file, LoRA strength, prompt and output name differ.
- **Files:** 28 of 28 inputs verified; the 3 Krea models and 5 LoRAs re-hashed after copying.
- **LoRA loading:** 39 Krea model loads, each "256 patches attached"; 0 "lora key not loaded"; the three checkpoints give different pixels for every reference.
- **Run:** 09:07:39-09:20:03 UTC, 12-22 s per image, peak VRAM 15,861 MiB, 0 out-of-memory errors.
- **Two stops before any image was made:** (1) the input check wrongly rejected ten small reference files, because Hugging Face lists no sha256 for them; they are now verified by git content hash. (2) ComfyUI's one-time welcome pop-up covered the Run button; F05's editor preflight, first left out, was restored.

## Files
Private HF `evaluation/phase9d_recreation/`: `result/images` (39), `result/faces`, `result/sheets_private/compare` and `/faces` (13 each: reference, C5, 1000, 1250, 1500), `contact.jpg`, `manifest.json`, sent jobs, workflows, logs. Image checksums: `configs/phase9d_recreation_images.sha256`. The sheets contain the private references: never publish them.

Scripts: `scripts/phase9d/` (`fetch_inputs.py`, `prep.py`, `run.sh`, `chain.sh`, `post.py`).
