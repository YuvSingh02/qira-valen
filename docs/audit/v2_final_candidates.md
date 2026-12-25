# Final V2 candidates (2026-12-26)
Status: **37 images, waiting for the owner's final review. No captions, no training.** List: `configs/v2_final_candidates.json`. Private folder: `dataset/final_v2_candidates`.

From the 38 approved: seven replaced by their hair edits, 060 left out, one hair edit rejected (its original stays). 38 - 1 = 37.

| Step | Result |
|---|---|
| Repairs | 006 thigh marks and 035 ghost ear removed by pixel repair on copies; 0 changed pixels outside the spots |
| Hair edits | 8 started, 15 generations with Klein 4B (E3 needed one), 7 accepted, 1 rejected (V1 19, straight without fringe) |
| Locked inner face | 0 changed pixels in all edits (eyes, nose, mouth, inner brows, inner cheeks, chin). Temples, outer cheeks, ears, neck and forehead were redrawn so the light fits |
| Clothes and body | 054, 056, V1 16, V1 10: 36 to 72 % of the picture is untouched. V1 08 and both wet edits: about 7 % untouched, so clothes, shoulders and background were redrawn to look the same |
| H10 | ponytail and shirt from attempt 1, face and fringe from attempt 2, joined without a model |

Face distance (dlib, lower is closer; V1 images average 0.45, maximum 0.55; other women 0.60). Best value against the approved references including the hairstyle references: H054 0.31, H056 0.36, H16 0.46, H10 0.43, H08 0.47, HL34 0.36, HSM 0.34; rejected edit 0.57. The tool is weak for profiles; those were judged by eye.

Near-duplicates: no exact copy. No scene appears twice. Closest pairs by image hash are the body masters among themselves (same wall and bikini, different angle).

Weak points: 8 of 37 show the same blue bikini and grey wall; 24 of 37 have soft indoor daylight; only three straight and three bun images; only one open smile. 052, 026 and H08 are the weakest likenesses that stayed.
Licence: contains Klein 9B output, non-commercial and private only (Q-R1, Q-R3).
