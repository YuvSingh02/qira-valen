# Qira V2 pilot (2026-12-25)
Status: **finished, waiting for the owner's visual approval.** No training, no further dataset images.

32 of 60 generations used: 26 direct Klein 4B, 6 CCC 4.01 (Klein 4B copy, 4 steps). Not counted: one CCC helper close-up per input image and four face-pass tests. No out-of-memory error. Scores are visual judgements, not measurements.

| Scene | Pick | Attempts | Verdict |
|---|---|---|---|
| 002 left profile, ponytail | d3 | 3 | good; true profile, full length |
| 005 beach, straight hair | d4 | 5 | partial; face good, but front view instead of three-quarter, body slimmer than the master |
| 008 wet hair, pool | d3 (face pass) | 3 | partial; body slimmer than the front master to the eye, second arm bent instead of hanging, face harder |
| 016 mirror selfie, bun | d2 | 2 | good; looks down at the phone |
| 025 right side, bun | d2 | 2 | good photo; not a full 90 degrees |
| 026 surprise, night | d1 | 1 | good |
| 034 laugh, seated, bun | d2 | 2 | good |
| 036 straight hair, night street | d2 | 3 | usable; likeness moderate |
| 046 restaurant laugh | d3 | 3 | very good |
| 049 wink, flash | d2 | 2 | very good |

Seven good, one usable, two partial. The planned gate (7 of 10, with one profile and one bare forehead) is met, narrowly.

CCC against direct, scenes 036 and 046, three each, same scene text: CCC kept the hair and general likeness, but its skin is smoother and shinier, the blue bikini top came through in 2 of 3 dress images, it gave one wrong head direction, and as wired here it takes one input picture and a square format. Direct had one bikini top and two wrong directions in its three tries, but accepts chosen references per angle and expression. Limits of the test: only two scenes; direct had its references changed between rounds, CCC did not.

Recommendation: direct Klein 4B as primary method, CCC 4.01 as fallback for front-facing portraits.

Rules learned: no body reference in clothed scenes (it adds arms and the bikini); for swimwear the full-body picture comes first; prompts of about 40 to 70 words.
Open: full-body swimwear shots drift slimmer than the master and small faces lose likeness. The face pass changed almost nothing. Before the full dataset: full-body swimwear at a tighter crop (head to knees, as in the master).
