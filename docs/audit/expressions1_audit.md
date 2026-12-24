# Expression batch (12 images) and proposed dataset V2

Result: **5 PASS / 6 HELD / 1 REJECT**. `final_v1` (31 images) is unchanged. `proposed_v2` = 31 + 5 = **36 images, waiting for the owner's decision.**
Verdicts are visual judgements against C5, not a face-recognition score.

| Expression | Head and shoulders | Waist-up |
|---|---|---|
| Laughter | HELD (seed 2026122701): crowded uneven teeth on one side, scrunched nose changes the face | **PASS** (2026122702): genuine laugh, clean teeth, right age, hands correct |
| Pleasant surprise | HELD (2026122703): weak expression, many freckles, uneven teeth | HELD (2026122704): good photo, but rounder face and different nose; reads as a smile |
| Quiet sadness | **PASS** (2026122705): subtle, strong likeness | **PASS** (2026122706): subtle, strong likeness, light freckles, hands correct |
| Subtle fear | REJECT (2026122707): unnatural forehead folds, heavy freckles, older | HELD (2026122708): clean photo, but no fear visible |
| Playful wink | HELD (2026122709): good wink, but repeats F1 framing | **PASS** (2026122710): clear wink, strong likeness, hands correct |
| Toothy smile | HELD (2026122711): pointed uneven teeth, repeats F1 framing | **PASS** (2026122712): natural teeth, strong likeness |

Covered now: laughter, sadness, wink, toothy smile. **Not covered: surprise and fear.** No retries were made.

## Image 28 of V1, rechecked at full resolution

The hand is normal: natural knuckles and fingers, partly hidden by the table edge. The pale shape behind it is smooth, with no fingers or nails, so it is not an extra hand; it is probably part of a seat or cushion, which cannot be confirmed. Image 28 stays.

## Proof

V2 checksums: `configs/proposed_v2.sha256`; its first 31 lines are identical to V1. Closest pair in V2: 6 of 64.
Two jobs of 221 nodes, 14 intended changes each. 12 new unique seeds. Reference close-up identical (max difference 0). 121 earlier images on the instance unchanged; `final_v1` checksums verified after generation. 0 exact duplicates. 334 s.

## Diversity of the proposed 36

| Aspect | V1 (31) | Proposed V2 (36) |
|---|---|---|
| Master outfit | 6 (19%) | 6 (17%) |
| Other outfits, all different | 25 | 30 |
| Close-up / medium / full | 8 / 9 / 14 | 9 / 13 / 14 |
| Frontal / turned / profile / behind | 9 / 14 / 5 / 3 | 10 / 18 / 5 / 3 |
| Plain / indoor / outdoor | 5 / 16 / 10 | 6 / 20 / 10 |
