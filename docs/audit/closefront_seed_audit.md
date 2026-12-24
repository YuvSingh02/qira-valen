# CLOSE-FRONT seed correction: 8 candidates (2026-12-24)

**Result: 0 of 8 match the master. Changing the seed does not fix the ageing.** The assumption in `batch1_audit.md` that seed 2608003 was the cause is wrong.

- Method: the exact batch 1 job, reduced to the CLOSE-FRONT pass (46 nodes). Asserted in code: only `2651:616 noise_seed` differs. Sent through the ComfyUI API, about 31 s each. Batch 1 files unchanged.
- Backup location: private HF `dataset/closefront_seeds/`.

| # | Seed | Identity | Skin and age vs master | Verdict |
|---|---|---|---|---|
| 1 | 2612701 | eyes, brows, lips, hair match | many freckles, forehead lines; older | REVIEW |
| 2 | 2612702 | match; cooler, greyish skin | dense freckles; older | REJECT |
| 3 | 2612703 | match | freckles, visible lines; older | REVIEW |
| 4 | 2612704 | match | heaviest freckles, eye lines; older | REJECT |
| 5 | 2612705 | match, warm tone | fewest freckles of the set; forehead lines; still older | REVIEW (closest) |
| 6 | 2612706 | match | rough texture, freckles; older | REJECT |
| 7 | 2612707 | match | dense freckles, small moles; older | REJECT |
| 8 | 2612708 | match, hair slightly purple | freckles, dry texture; older | REVIEW |

Constant across all seeds, so not random: added freckles, coarser skin, more years. Eyes, lips, bangs and face shape hold every time.

Likely cause (not tested): in the master the face is small, and the pass prompt asks for an "extreme close-up", "face visible in detail". The model has to invent skin detail and invents freckles and lines.

**Gate:** the six dependent images were NOT rerun; they would inherit the same skin.
