# Dataset batch 1: Mick's 24 passes on the C5 master (2026-12-24)

**7 PASS / 9 REVIEW / 8 REJECT = 29 % PASS** (F05 Option A with the same settings: 50 %). Private, licence Q-R1 open.

## Proof of the run
- Queued through the real ComfyUI editor; success; 24 images, 1024x1024, 704 s.
- Job sent for Qira vs the job the same editor builds from the F05 Option A file: 749 vs 749 nodes, exactly 2 inputs differ (#535 image, #3014 beach prompt). Models, LoRA 0.35, euler, 20 steps and all seeds are identical.
- Exact duplicates: 0. Hash-flagged near pairs share framing only; checked by eye.
- Backup: private HF `dataset/batch1/` (69 files at first upload, 0 bad).

## Verdicts
| Pass | Verdict | Reason |
|---|---|---|
| T-POSE | PASS | Anchor. Face, hair and hourglass match; hands and feet clean. |
| BACK-VIEW | PASS | Anchor. Hair and body match; a small bracelet was added. |
| HIGH-ANGLE | PASS | True high angle, clear surprised expression, best face match of the expressions. |
| LOW-ANGLE | PASS | Lying on a couch (Mick's label is misleading). Face matches; hands and foot clean. |
| FOREST | PASS | Squatting, eyes down, warm light. Face matches; hands and feet clean. |
| SIDE-WALK | PASS | Side view walking. Profile plausible, slightly soft; hands clean. |
| CANYON | PASS | Back view, arms raised. Hair and body match; a ring was added. |
| CLOSE-FRONT | REVIEW | Anchor. Structure matches, but freckles and lines the master does not have; reads older. |
| BACKLIT | REVIEW | Eyes closed, good expression; freckles and lines inherited from CLOSE-FRONT. |
| CLOSE-SMILE | REVIEW | Good smile; hard sun adds texture and age. |
| FLYING | REVIEW | Face matches well; visible halo around the hair, looks composited. |
| OFFICE | REVIEW | Plausible face looking down; small red marks on the cheek; leggings became trousers. |
| BEACH | REVIEW | Good outfit variety; wet, sunlit face reads older. |
| FLYING-LAVA | REVIEW | Night by a car. Face broader and older. |
| NIGHTCLUB | REVIEW | Face wider, arm heavier than the master. |
| COFFEE | REVIEW | No face visible; hands look older. Little identity value. |
| CLOSE-PROFILE | REJECT | Dense freckles and moles the master does not have; reads older. |
| CLOSE-ANGRY | REJECT | Strong ageing and freckles. |
| CLOSE-SAD | REJECT | Dense blotchy freckles, aged. |
| PARK-SMOKE | REJECT | Reads about 15 years older; leggings malformed at the waist. |
| DECKCHAIR | REJECT | Reads much older; large hand. |
| BED | REJECT | Dirt-like blotches on face and shirt. |
| SKY-LOOKUP | REJECT | True low angle, but shoulders and arms are muscular and broad. |
| RUNNING | REJECT | Aged, strained face; muscular body. |

## Findings
1. **CLOSE-FRONT is the main problem.** Seed 2608003 was selected for F05. On Qira it adds freckles, lines and years. All 6 passes that use it as a reference are REVIEW or REJECT (0 of 6 PASS). This is the same inheritance pattern F05 documented.
2. **Of the 9 passes that use T-POSE, 4 PASS.** Failures there come with hard or coloured light, or strain.
3. **Muscular drift** in SKY-LOOKUP and RUNNING.
4. All 7 PASS images show the master outfit, and all but two of them are studio-like or face-away views. There is no PASS close-up yet, so this batch alone is not a usable dataset.

## Proposed next step (needs approval, not run)
Repeat the F05 anchor step: a few CLOSE-FRONT candidates with different seeds only, same graph and settings. The owner or a strict QC picks one that matches the master's skin. Then rerun the passes that depend on it, before any new targeted shots.
