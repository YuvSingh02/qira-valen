# Instagram Posts 02 to 08 (2026-12-29 UTC)

**Result: 56 of 56 slides pass the assistant's review; the owner has not approved them yet. Nothing published, no training, no model or master changed.**

- **77 of 140 generations**: 56 first candidates and 21 retries. 38 selected photos are first attempts. All 77 are kept in `all_attempts/`.
- Generation 969 s, about USD 0.18. Whole job 22:17 to about 22:59 UTC, about 42 min, about USD 0.46.
- Krea 2 Turbo, verified workflow, V2 LoRA step 1500 at 0.80, 1024 x 1280, no style LoRA; LoRA and trigger off for slides 03 and 06. No face swap, pasting or retouching. Exports 1080 x 1350 at exact 4:5.
- Prompts and seeds: `configs/posts02_08.json`. Selection: `configs/posts02_08_selection.json`.

## Honest weak points
- **Car, Post 07:** very similar, not the same. Grille bars differ between 01 and 02, and the dashboard in 06 cannot be proven to match. Text prompts alone cannot lock one vehicle.
- **Rooms:** small differences remain (hotel bed in the 03/04 mirror, studio windows in Post 04, restaurant wall colour in 05/04 and 05/05).
- **Laughter:** 02/08 is a broad smile rather than a full laugh.
- **Unasked details:** phones in 04/03 and 08/06, parts of other people in 05/08 and 08/06.
- **Age** reads about 26 to 30 (visual judgement).
- **Selfies** 02/04, 06/04 and 08/04 show both arms reaching to the camera. The wide-angle look is mild; no slide has a true fisheye curve.
- **Prompts** run 51 to 127 words; the fixed opening, hair and wardrobe take up much of that.

## Slides
Distance = dlib distance to the approved V2 master, a rough guide only (up to 0.05 measuring noise; profile and tilted faces score high by nature, such as 03/05, 04/02 and 04/05).

| Slide | Attempt | Seed | Distance | Note |
|---|---|---|---|---|
| 02/01 | P02_S01_a1 | 620101 | 0.462 |  |
| 02/02 | P02_S02_a2 | 620202 | 0.439 | retry: first had a garbled street sign |
| 02/03 | P02_S03_a1 | 620301 | - |  |
| 02/04 | P02_S04_a1 | 620401 | 0.441 | small smile; both arms reach to the camera |
| 02/05 | P02_S05_a1 | 620501 | 0.412 |  |
| 02/06 | P02_S06_a2 | 620602 | - | retry: first showed a different bag |
| 02/07 | P02_S07_a1 | 620701 | 0.444 |  |
| 02/08 | P02_S08_a1 | 620801 | 0.406 | first attempt kept; retry had a stranger's face at the edge. Broad smile rather than a full laugh |
| 03/01 | P03_S01_a1 | 630101 | 0.419 |  |
| 03/02 | P03_S02_a1 | 630201 | 0.454 |  |
| 03/03 | P03_S03_a1 | 630301 | - |  |
| 03/04 | P03_S04_a1 | 630401 | 0.412 | dark bedpost in the mirror does not match the bed in 02 and 07; faint logo-like mark on the phone |
| 03/05 | P03_S05_a1 | 630501 | 0.653 |  |
| 03/06 | P03_S06_a1 | 630601 | - |  |
| 03/07 | P03_S07_a2 | 630702 | 0.452 | retry: first headboard had dark wood trim |
| 03/08 | P03_S08_a1 | 630801 | 0.334 |  |
| 04/01 | P04_S01_a1 | 640101 | 0.385 |  |
| 04/02 | P04_S02_a2 | 640202 | 0.664 | retry: first had unrealistic springs; now lying on the reformer |
| 04/03 | P04_S03_a1 | 640301 | - | plain green matcha instead of layers, a phone appears |
| 04/04 | P04_S04_a2 | 640402 | 0.443 | retry: confusing kneeling pose before; faint mark on the phone |
| 04/05 | P04_S05_a1 | 640501 | 0.716 |  |
| 04/06 | P04_S06_a2 | 640602 | - | retry: padding now black as in 02 and 04; window frames differ from 02 |
| 04/07 | P04_S07_a1 | 640701 | 0.424 |  |
| 04/08 | P04_S08_a1 | 640801 | 0.425 |  |
| 05/01 | P05_S01_a1 | 650101 | 0.488 |  |
| 05/02 | P05_S02_a3 | 650203 | 0.451 | third attempt: feet were cut off in the first two; figure is small in the frame |
| 05/03 | P05_S03_a1 | 650301 | - |  |
| 05/04 | P05_S04_a1 | 650401 | 0.411 |  |
| 05/05 | P05_S05_a1 | 650501 | 0.469 | wall is cream here, green in 04 |
| 05/06 | P05_S06_a2 | 650602 | - | retry: first had no candle |
| 05/07 | P05_S07_a1 | 650701 | 0.424 | toes of the front foot touch the lower edge |
| 05/08 | P05_S08_a2 | 650802 | 0.401 | retry: matches the white tablecloth; part of a dinner companion at the edge |
| 06/01 | P06_S01_a1 | 660101 | 0.451 |  |
| 06/02 | P06_S02_a1 | 660201 | 0.438 |  |
| 06/03 | P06_S03_a1 | 660301 | - |  |
| 06/04 | P06_S04_a1 | 660401 | 0.461 | both arms reach to the camera |
| 06/05 | P06_S05_a2 | 660502 | 0.512 | retry: first showed two beds |
| 06/06 | P06_S06_a1 | 660601 | - | shelf looks darker than in 07 |
| 06/07 | P06_S07_a1 | 660701 | 0.391 |  |
| 06/08 | P06_S08_a2 | 660802 | 0.443 | retry: real laugh |
| 07/01 | P07_S01_a2 | 670102 | 0.407 | retry: first car had four headlights; grille bars run horizontally, in 02 vertically |
| 07/02 | P07_S02_a2 | 670202 | 0.475 | retry for the matching car; front foot close to the lower edge |
| 07/03 | P07_S03_a1 | 670301 | - |  |
| 07/04 | P07_S04_a2 | 670402 | 0.426 | retry: first had jeans instead of shorts |
| 07/05 | P07_S05_a3 | 670503 | 0.471 | third attempt: door and roof were wrong before |
| 07/06 | P07_S06_a1 | 670601 | - | dashboard and mirror are not proven to be the same car |
| 07/07 | P07_S07_a1 | 670701 | 0.505 |  |
| 07/08 | P07_S08_a1 | 670801 | 0.423 |  |
| 08/01 | P08_S01_a2 | 680102 | 0.455 | retry: first face had drifted (fuller lips, too smooth skin) |
| 08/02 | P08_S02_a2 | 680202 | 0.451 | retry: toes were cut off |
| 08/03 | P08_S03_a1 | 680301 | - |  |
| 08/04 | P08_S04_a1 | 680401 | 0.493 | both arms reach to the camera; soft pout |
| 08/05 | P08_S05_a1 | 680501 | 0.467 |  |
| 08/06 | P08_S06_a1 | 680601 | - | part of a stranger's arm at the edge, a phone appears |
| 08/07 | P08_S07_a1 | 680701 | 0.45 |  |
| 08/08 | P08_S08_a2 | 680802 | 0.45 | retry: real laugh |
