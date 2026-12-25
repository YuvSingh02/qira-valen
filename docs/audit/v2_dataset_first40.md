# Qira V2 dataset, first 40 images (2026-12-25)
Status: **provisional 40, waiting for the owner.** No training. Private evaluation only until licensing is resolved.

40 images: 33 new, 7 from the pilot and the 9B tests (016, 025, 026, 034, 036, 046, 049). 24 from Klein 9B in CCC 4.01, 16 from Klein 4B. Pilot versions of 002, 005 and 008 were replaced because of slim hips, small face or cropping.
Selection was made by eye by the assistant, not by the owner. No near-duplicate by image hash (closest pair 8 of 64 bits: 023 and 040, different expression, clothes and room).

**Attempts:** 66 for the 33 new images (49 with 9B, 17 with 4B). Typical reasons for rejection: older than 25, bikini showing in clothed waist-up scenes, wrong hair, garbled logo, odd fingers, waxy skin, wrong expression.

**Corrections that worked:** canvas 960x1344 (same shape as the master) for body shots; pass 2702 without the body picture for clothed waist-up shots; full outfit named in the text.

**Hip / waist, read by eye (about 5 % error):** master 1.72; 001 1.72; 008 1.62; 005 1.61. The earlier 9B pool images had 1.39 to 1.57.

**Time and cost on the RTX 5070 Ti at USD 0.227/h:** 68.6 min of generation (9B 64.7, 4B 3.9), about USD 0.26; 73.7 min from start to last image, about USD 0.28. Review time after that, earlier tests and bandwidth not included.

Balance: wavy 17, straight 7, ponytail 6, bun 6, wet 4. Full body 10, three-quarter body 7, waist-up 7, head and shoulders 6, close-up 10. "Full body" is framed head to knees or thighs, not to the feet. Expression, light and view follow the plan rows; deviations are in the notes.

Provenance: `accepted40/manifest.json` in the private backup holds model, workflow, steps, seed, prompt, input hashes, licence and sha256 for each image; field `group` separates klein9b and klein4b.

| Row | Model | File | Check | Note |
|---|---|---|---|---|
| 001 | 4B | dataset/QV2-001_f4.png | good | close in pose to the front master |
| 002 | 9B | dataset/QV2-002_n1.png | good | - |
| 003 | 9B | dataset/QV2-003_n2.png | look first | heavier upper arms, small face |
| 005 | 9B | dataset/QV2-005_n1.png | good | - |
| 006 | 9B | dataset/QV2-006_n3.png | good | rear view, no face |
| 008 | 4B | dataset/QV2-008_f1.png | good | - |
| 010 | 9B | dataset/QV2-010_n1.png | good | hair lighter brown than the master |
| 011 | 9B | dataset/QV2-011_n1.png | good | - |
| 013 | 9B | dataset/QV2-013_n1.png | good | cropped above the knees |
| 015 | 4B | dataset/QV2-015_f2.png | good | - |
| 016 | 4B | pilot/QV2-016_d2.png | good | looks down at the phone, fitted leggings |
| 018 | 4B | dataset/QV2-018_f3.png | look first | reads as worried surprise |
| 019 | 9B | dataset/QV2-019_n2.png | look first | - |
| 020 | 4B | dataset/QV2-020_f1.png | good | - |
| 023 | 9B | dataset/QV2-023_n1.png | good | - |
| 024 | 9B | dataset/QV2-024_n1.png | look first | looks slightly older than 25 |
| 025 | 4B | pilot/QV2-025_d2.png | good | not a full 90 degree profile |
| 026 | 4B | pilot/QV2-026_d1.png | good | - |
| 027 | 4B | dataset/QV2-027_f1.png | good | raised hand from the plan is missing |
| 029 | 9B | dataset/QV2-029_n2.png | good | - |
| 030 | 9B | dataset/QV2-030_n1.png | good | - |
| 034 | 4B | pilot/QV2-034_d2.png | good | eyes nearly closed by the laugh |
| 035 | 4B | dataset/QV2-035_f2.png | look first | likeness moderate |
| 036 | 9B | k9/images/QV2-036_k3.png | good | cropped at the thigh |
| 037 | 9B | dataset/QV2-037_n1.png | good | close to a profile |
| 039 | 9B | dataset/QV2-039_n1.png | good | strong frown lines |
| 040 | 4B | dataset/QV2-040_f2.png | good | hair darker, likeness good |
| 043 | 9B | dataset/QV2-043_n1.png | good | rear view, no face |
| 044 | 9B | dataset/QV2-044_n2.png | good | delighted surprise, flash light |
| 046 | 4B | pilot/QV2-046_d3.png | good | - |
| 047 | 9B | dataset/QV2-047_n1.png | look first | warm cast |
| 049 | 9B | k9/expressions/QV2-049_k9.png | good | - |
| 050 | 4B | dataset/QV2-050_f1.png | look first | likeness moderate |
| 051 | 9B | dataset/QV2-051_n1.png | good | - |
| 052 | 9B | dataset/QV2-052_n1.png | good | strong frown |
| 053 | 4B | dataset/QV2-053_f1.png | look first | face tilted, likeness moderate |
| 054 | 9B | dataset/QV2-054_n1.png | good | - |
| 056 | 9B | dataset/QV2-056_n2.png | good | - |
| 057 | 4B | dataset/QV2-057_f3.png | good | - |
| 060 | 9B | dataset/QV2-060_n1.png | good | only one side of the face visible |
