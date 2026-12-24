# Soft-light set 2 (12 images)

Result: **6 PASS / 6 REVIEW / 0 REJECT**. Dataset total: **16 PASS**. Verdicts are visual judgements against C5, not a face-recognition score.

| Image | Verdict | Reason |
|---|---|---|
| I01-FRONT-NEUTRAL | REVIEW | Strong likeness, but freckles and brown spots clearly beyond C5, and nearly the same framing as EYES-CLOSED |
| I02-PROFILE | REVIEW | Good profile and age, but two dark moles C5 does not have, plus freckles |
| I03-THREEQ-SMILE | PASS | Strong likeness, natural soft smile, faint freckles. Slightly strong cheek folds (C5 has them too) |
| I04-SOFA-LAUGH | REVIEW | Good scene, but the laugh and direct sun add eye and cheek lines: looks well over 30 |
| I05-ARMCHAIR-BOOK | PASS | Good face, seated anatomy correct. A pencil appeared; one boot is cut by the frame |
| I06-KITCHEN-STAND | PASS | Good likeness, clean skin, hands and crossed legs correct |
| I07-HALLWAY-WALK | PASS | Good likeness and stride. Thin bracelets were added |
| I08-DESK-THINK | PASS | Good likeness and hands. Tiny glint artefact in the hair |
| O01-STREET-WALK | REVIEW | Clothes and stride good, but the small face looks older and the eyes brownish instead of green |
| O02-LAKE-STAND | PASS | Good likeness and correct hands; overcast light worked |
| O03-BENCH-LAUGH | REVIEW | Laugh closes the eyes and adds lines: looks older than C5 |
| O04-COAST-THINK | REVIEW | Good likeness and age, but a dark patch near the hairline and small spots on the cheek |

## Proof

Two jobs of 221 nodes. Changes against batch 1: STYLE (emptied), 7 prompt texts each, and in job 2 the six image seeds + 1. Reference close-up identical to the approved one in both (max difference 0). All 30 earlier images unchanged. 334 s of generation.

## Duplicates (10 earlier PASS + 12 new)

0 exact. Closest perceptual-hash distances: 6 of 64 (EYES-CLOSED / I01; T-POSE / O01), 7 (I01 / I03; T-POSE / BACK-VIEW). By eye only EYES-CLOSED / I01 is a near-repeat (same framing and spots, different eyes and clothes); I01 is not in the dataset.
Cause: job 1 reused the seeds of soft set 1 (our mistake, should have been shifted too).

## Diversity of the 16 PASS images

| Aspect | Count |
|---|---|
| Outfit | 7 master outfit (44%), 9 different single outfits |
| Framing | 3 close-up, 2 waist-up, 11 knees-up or full-body |
| View | 7 frontal, 6 turned or three-quarter, 1 profile, 2 from behind |
| Setting | 6 plain studio, 7 indoor rooms, 3 outdoors |
| Expression | 3 soft smiles, 1 anger, 1 surprise, 0 laughs; the rest neutral, thoughtful or face not visible |

Gaps: close-ups (above all frontal with open eyes), a clean profile, laughter, outdoors, and fewer master-outfit images in proportion.
