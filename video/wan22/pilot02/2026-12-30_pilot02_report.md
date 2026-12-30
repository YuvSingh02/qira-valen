# WAN 2.2 pilot 02: Qira V2 character LoRA (2026-12-30 UTC)

**Result: better than Pilot 01 in portraits and in both videos, not in every picture. Recommended checkpoint: step 1,500. The likeness goal set before training was not reached in stills, so this is a better test version, not a production LoRA.**

## Run
| | |
|---|---|
| GPU | RTX 6000 Ada, Vast.ai 68792158 |
| Settings | `train.yaml`: 768 px, 3,000 steps, 8-bit, named bf16 repo, Comfy substitution off (confirmed in the log) |
| Training | 06:30 to 10:02 UTC, 3.7 s/step, no errors, peak 39.0 of 49.1 GB |
| Checkpoints | 12 pairs, every 250 steps, all kept |
| Early stop | not used: the stop conditions were never met two checks in a row |

## Overfitting test
Eight stills per checkpoint, rules fixed before training (`score_pilot02.py`). Distance to the approved V2 master, lower = more like Qira, about 0.05 noise.

| | Base WAN | Pilot 01 | 500 | 1000 | **1500** | 2000 | 2500 | 3000 |
|---|---|---|---|---|---|---|---|---|
| Qira, 5 pictures, goal 0.42 | 0.53 | 0.45 | 0.50 | 0.47 | **0.46** | 0.46 | 0.45 | 0.44 |
| Qira, 3 portraits | 0.51 | 0.46 | 0.50 | 0.43 | **0.42** | 0.42 | 0.41 | 0.41 |
| Other woman, reject below 0.55 | 0.70 | 0.61 | 0.58 | 0.49 | **0.58** | 0.46 | 0.54 | 0.46 |
| Similarity to closest training photo | 0.45 | 0.53 | 0.52 | 0.55 | **0.54** | 0.54 | 0.56 | 0.57 |

- **Why 1,500:** 1000, 2000, 2500 and 3000 are rejected because another woman, prompted without the trigger, takes on Qira's face. 500 has the weaker likeness. No step reached the goal of 0.42, so 1,500 is the best available, not a pass.
- **More steps did not help:** after 1,500 the likeness moves within noise.
- **Leak values jump** between steps (one picture each, and the head pose differs), so the ranking is less certain than the table looks.
- **Copying:** no single picture above 0.77 similarity (limit 0.85) and no copied photo seen.
- **Prompt following:** new jacket, blonde bob, other woman and man all as asked at every step.

## By eye at step 1,500
- Identity: face shape, parted bangs and eyes closer than Pilot 01. Freckles mostly missing. The ski jacket picture is worse than Pilot 01 (0.57 against 0.40), a turned face.
- Skin: softer light and some texture, less plastic than Pilot 01, still smoother than the master.
- Body: natural proportions at 1500, 2500 and 3000. At 500, 1000 and 2000 the same prompt gave a view from above with a large head. Not reliable. Body shape was judged by eye only, not measured against the V2 body references.

## Videos, step 1,500 against Pilot 01 step 1,000
Same prompts, seeds and settings, 81 frames, 640 x 800, 16 fps.

| | Head turn P01 | Head turn P02 | Walking P01 | Walking P02 |
|---|---|---|---|---|
| Mean distance to master, front frames | 0.45 | **0.40** | 0.58 | **0.53** |
| Worst front frame | 0.51 | **0.45** | 0.69 | **0.59** |
| Last face against first face of the clip | 0.15 | 0.15 | 0.32 | 0.31 |
| Face found, every 4th frame | 21/21 | 21/21 | 21/21 | 21/21 |

- Head turn: closer to Qira in almost every front frame, parted bangs, returns to the same face. No flicker or warping seen.
- Walking: steady and natural, body in proportion. Face only 53 to 76 pixels high. Feet leave the picture, she walks on the road instead of the pavement, bangs become blunt.
- Checked on frames and numbers, not by watching playback. Two clips per version.

## Cost
06:30 to about 11:25 UTC, 4.9 h, **about USD 3.25** of the approved 3.50 (USD 0.662/h, storage and bandwidth not included). Preparation before that: USD 0.46.

## Backup and unchanged files
- Private `yuvraj1205/qira-valen-private`: `qira_v2/video/wan22/pilot02/` (12 checkpoint pairs, optimizer, config, previews, logs) and `pilot02_eval/` (stills, frames, videos, scores). Every file compared by hash.
- Pilot 01 files, both Krea LoRAs and the toolkit checkout: same hashes as before the run.

## What probably limits it (not proven)
- 36 photos, few with a turned face in unusual light, and no moving pictures.
- Leaking comes with training on one person only. Pictures of other people as a counterweight (regularisation) were not used.
- Several settings changed at once, so the gain cannot be traced to one of them.

No further training without the owner's approval.
