# Captions for final dataset V2 (36 images)

Trigger: `Q1r4V4l3n`. Result: 36 of 36 pairs verified. **All 36 raw captions were corrected**, most because the expression or the framing was missing.
Caption texts are private (Hugging Face `captioning/` and `dataset/training_v2/`), never in git. Checksums: `configs/final_v2.sha256` (images), `configs/final_v2_captions.sha256` (final captions).

## Method (F05 Phase 5)

- Mick's Dataset Tagger 1.5, F05's Krea 2 working copy. Exactly 2 values changed: trigger word and dataset path. Mick's original is untouched.
- Preset `12 - Krea 2`, `Qwen/Qwen3-VL-4B-Instruct` @ `ebb281e` in FP16, 12 of 12 files (8.89 GB) hash-verified.
- ComfyUI started with `HF_HUB_OFFLINE=1 USE_HUB_KERNELS=0`, both confirmed in the running process.
- Queued with the visible Run button of the real editor: 15 job nodes, success, 100 s, 36 captions.
- Every caption was compared by eye with its image. One reviewer.

## Rules checked on every final caption

Starts with the trigger, used once; one sentence; clothing, pose, view, framing, light and background; expression wherever the face is visible (02 and 06 show her from behind); no hair, eye colour, skin, age or body-shape words.
Each caption uses "she" or "her" once or more. F05's later checkpoints sometimes drew a man, and F05's notes suspect captions that never name the gender. Mick's preset does not ask for it, so nothing more explicit was added.

## Corrections

| Image | Problem in the raw caption |
|---|---|
| qira_01 | expression missing; light is daylight, not studio |
| qira_02 | top is a racerback, not strapless; bracelet missing |
| qira_03 | expression and framing missing |
| qira_04 | expression and framing missing |
| qira_05 | profile view and expression missing |
| qira_06 | view from behind missing; clothing colours |
| qira_07 | lips are closed, not parted; close-up missing |
| qira_08 | described hair; close-up missing; neckline |
| qira_09 | annoyed expression missing |
| qira_10 | described hair; close-up missing |
| qira_11 | open book, not notebook; expression missing |
| qira_12 | full-body framing missing |
| qira_13 | daylight from the left, not overhead light |
| qira_14 | framing missing |
| qira_15 | framing missing; jacket colour |
| qira_16 | described hair; close-up missing |
| qira_17 | looks at the camera, not away; close-up missing |
| qira_18 | direction and expression missing |
| qira_19 | expression and close-up missing |
| qira_20 | front view, not profile; open smile missing |
| qira_21 | scattered utensils and plants on the right were wrong |
| qira_22 | expression missing |
| qira_23 | waist-up, not mid-thigh; red raincoat |
| qira_24 | view from behind and expression missing |
| qira_25 | three-quarter view, not profile |
| qira_26 | expression missing |
| qira_27 | expression and nail polish missing |
| qira_28 | soft smile missing |
| qira_29 | side profile and expression missing |
| qira_30 | soft smile missing; view added |
| qira_31 | framing and view missing |
| qira_32 | short-sleeved shirt; framing missing |
| qira_33 | described hair and skin; eyes are lowered, not closed; sadness missing |
| qira_34 | sadness missing; wrong framing remark |
| qira_35 | leans, does not sit; one closed eye and framing |
| qira_36 | invented book titles; toothy smile missing; not centred |

## Files

`captioning/captions_raw/` untouched tagger output; `captioning/captions/` corrected; `dataset/training_v2/` 36 PNG + 36 TXT, byte-checked against both; `dataset/final_v2/` frozen images.
