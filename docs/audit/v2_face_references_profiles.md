# V2 facial references: profiles, second round (2026-12-25)
Status: **waiting for the owner.** 6 of 6 generations used, 3 per side, none hidden. No dataset, no training.
Owner approved Candidate 2 for the open smile, left three-quarter and right three-quarter.

Method: one drawn outline (`scripts/v2/profile_refs.py`), vertical proportions measured on the V2 front master; nose projection is a drawing decision, because no master shows it. The drawing is flipped for the other side, no photo is. Identity images: V2 front face crop and the approved three-quarter of the same side. Klein 4B, 4 steps, separate seeds.

| Candidate | Angle | Face | Hair | Verdict |
|---|---|---|---|---|
| Left 4 | about 90, tiny far-brow speck | best left face, young | copied the drawing, unusable | face only |
| Left 5 | far lashes visible | older, freckles, creases | good waves, shorter | reject |
| Left 6 | near 90, trace of far lashes | good, slightly soft focus | good, very dark | best complete left |
| Right 4 | about 90, tiny lash speck | young, waxy skin | copied the drawing, unusable | reject |
| Right 5 | true 90 | good, young, skin a little smooth | good waves, curtain bangs | **recommended** |
| Right 6 | trace of far lashes | soft focus | blurry | reject |

The two sides now share nose, lip and chin proportions. Hair is shorter than the master (shoulder instead of chest).
Private store: `v2/face_references_profiles`.
