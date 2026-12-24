# Soft-light set 3 (12 targeted images)

Result: **7 PASS / 5 REVIEW / 0 REJECT**. Dataset total: **23 PASS**. Verdicts are visual judgements against C5, not a face-recognition score.
Owner's rule: minor natural skin imperfections are acceptable.

| Image | Seed | Verdict | Reason |
|---|---|---|---|
| F1-FRONT-NEUTRAL | 2026122501 | PASS | Very strong likeness, light freckles |
| F2-FRONT-SMILE | 2026122502 | PASS | Very strong likeness; faint lines under the eyes |
| F3-FRONT-OUTDOOR | 2026122503 | PASS | Strong likeness under overcast light; slight under-eye shadow |
| P1-PROFILE-LEFT | 2026122504 | REVIEW | Three-quarter instead of full profile; glossy patch under the eye, freckled cheek |
| P2-PROFILE-RIGHT | 2026122509 | PASS | Clean true profile, natural skin. C5 has no profile view, so the nose shape cannot be confirmed |
| T1-THREEQ-CALM | 2026122505 | PASS | Strong likeness, clean skin |
| T2-THREEQ-AMUSED | 2026122507 | REVIEW | Good expression, but dark uneven cheek and freckled nose |
| T3-THREEQ-THINK | 2026122508 | REVIEW | Good likeness and age, but many freckles and a dark spot on the nose |
| W1-CAFE-SMILE | 2026122506 | REVIEW | Good smile and age, but unnatural yellow streaks at the brow and eye corners, several moles on the arms, and almost the same pose as W2. First marked PASS, corrected after enlarging the face |
| W2-STUDIO-SMILE | 2026122510 | PASS | Natural open smile, strong likeness |
| C1-COFFEE-CANDID | 2026122511 | PASS | Natural candid, hands correct. She holds the mug instead of pouring |
| C2-FLOWERS-CANDID | 2026122512 | REVIEW | Excellent photo, but the face is rounder and the fringe is different: identity drift |

## Proof

Two jobs of 221 nodes, 14 intended changes each (STYLE, 7 prompt texts, 6 own seeds). All 12 seeds unique and not found in earlier jobs of batch 1, soft set 1 or 2. Reference close-up identical to the approved one (max difference 0). All 62 earlier images on the instance unchanged. 334 s of generation.

## Duplicates (all 16 earlier PASS + 12 new)

0 exact. Closest perceptual-hash distances (of 64): F1 / F2 = 3, W1 / W2 = 4, then 6 (EYES-CLOSED / F2, F1 / P1, I03 / F1).
By eye: F1 / F2 share head position and framing, but differ in expression, clothes and background. W1 / W2 share the pose of head and smile, but differ in arms, clothes and setting. W1 is held for REVIEW; the others are kept. EYES-CLOSED, F1 and F2 all repeat the reference's head position, so further frontal close-ups at this framing would add little.

## Diversity of the 23 PASS images

| Aspect | Count |
|---|---|
| Outfit | 7 master outfit (30%, was 44%), 16 different single outfits |
| Framing | 8 close-up, 4 waist-up or medium, 11 knees-up or full-body |
| View | 11 frontal, 8 turned or three-quarter, 2 profile, 2 from behind |
| Setting | 7 plain wall or studio, 11 indoor rooms, 5 outdoors |
| Expression | 5 closed smiles, 2 open smiles, 1 anger, 1 surprise, 14 neutral, thoughtful or face not visible |

Gaps: a left profile close-up, more outdoors, more seated and active poses, more turned heads.
