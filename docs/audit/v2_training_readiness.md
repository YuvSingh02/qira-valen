# V2 training readiness (2026-12-26)
Status: **dataset ready, training not started. Needs the owner's approval, a larger rented GPU and the licence limits below.**

| Check | Result |
|---|---|
| Images | 36 approved (37 candidates minus QV2-052), frozen in `dataset/final_v2`, checksums match the candidates |
| Pairs | 36 PNG + 36 TXT in private `qira_v2/dataset/training_v2`, same names, all hashes verified |
| Duplicates | 0 exact image copies, 0 identical captions; most alike captions: QV2-PL and QV2-PR (left and right profile, otherwise the same scene) |
| Format | all RGB, readable, shortest side 864 px or more, 5 shapes |
| Buckets at 1024 | 912x1136: 16, 1024x1024: 9, 864x1200: 6, 848x1200: 3, 768x1360: 2 (own calculation with 16 px steps, trainer may round differently) |
| Trigger | `Q1r4V4l3n`, exactly once, first word in every caption |
| Config | `configs/qira_v2_krea2_lora.yaml`: V1's proven settings; only name and dataset folder differ (checked field by field) |

## Captions
Mick's Dataset Tagger 1.5, Krea 2 preset unchanged, Qwen3-VL-4B-Instruct `ebb281e`, 12 of 12 files verified, run through the real editor in 90 s. Only trigger and folder were changed. The node pack added one Python package (bitsandbytes 0.51.0); no existing package changed.
All 36 raw captions were corrected. The preset tells the model to leave hair out, so no raw caption named the bangs; other raw errors: 008 and 035 described as cropped although the feet are visible, QV1-33 with closed eyes, invented letters on the cup in 020, permanent traits (dark hair, freckles, toned midsection, cheekbone) in several.
Rules in the final captions (checked by script, then read against every picture twice): hairstyle everywhere; bangs or "no bangs and her forehead bare" wherever the front hairline is visible; expression, view with direction, framing, clothes, light, background; no hair colour, eye colour, skin, face shape, body shape or age. 43 to 62 words.
Repeated look: all 8 royal blue bikini pictures name it, and every plain grey wall is named (11 captions, one of them beige-grey).

## Known limits
- 22 of 36 are wavy; ponytail 5, wet 4, bun 3, straight 2. 26 with bangs or their usual cut, 10 without.
- 23 of 36 have soft indoor daylight; one night picture, one surprise, one open smile.
- 026 and H08 are the weakest likenesses that stayed. H054 has small stains on the sweatshirt, named in the caption.
- Contains FLUX.2 Klein 9B output: private and non-commercial only (Q-R1, Q-R3). Krea 2 licence terms also apply (Q-R2).

## What training needs
- V1 used 24.6 GB of video memory at its peak, so this 16 GB card cannot run the proven settings. A card with 32 GB or more has to be rented.
- To install there: AI Toolkit `5686b55`, Krea 2 Raw (26.3 GB), Qwen-Image VAE.
- V1 speed: 2.58 s per step without previews. 1,500 steps about 65 min, 3,000 steps about 2 h 10 min, plus setup and previews. V1's card cost USD 0.734/h, so roughly USD 1.50 to 3.00.
- Recommendation: checkpoints every 250 steps, pause at 1,500 as in V1, compare with V1 on identical prompts and seeds, then decide about more steps.
