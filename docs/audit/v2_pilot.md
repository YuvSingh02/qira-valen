# Qira V2 pilot (2026-12-25)
Status: **prepared, not run.** The connection to the GPU instance was lost before the first image. 0 of 60 generations used.

Owner's decisions: primary photographic references are open smile 2, left three-quarter 2, right three-quarter 2, left profile 1, right profile 2. Left 4 and Right 5 of the second round serve as geometric guidance only, never as model input. Realistic skin, natural hair and identity come before a perfect 90 degree angle. No more profile candidates.

Plan: 10 scenes, at most 6 candidates each. Direct Klein 4B on all ten; on QV2-036 and QV2-046 three direct against three from CCC 4.01 (Klein 4B copy, same prompt text, 4 steps). CCC draws helper images first; they are reported separately. Continue only if at least 7 scenes give one image that passes, including one profile and one bare forehead.

Steps: `run_pilot.sh check`, `gen 1`, review, further rounds, `ccc inspect`, `ccc run`, `faces`, review, private backup, stop for the owner.
The CCC script has not been tested on the instance; run `ccc inspect` first.
