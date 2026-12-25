# Phase 9D revision 2: 04, 06, 08, 11, 12 (2026-12-25)

5 images, one attempt each. Checkpoint 1500 @ 0.80, Elusarca 0.60, 8 steps, original seeds and sizes. No training or downloads. **Gate: owner review.** The other 8 rewritten prompts were not run.

One reviewer's visual judgement (Claude), one seed per reference. Judged against the reference after the agreed changes.

| Ref | Mode | Identity | Body vs C5 | Clothing | Pose | Framing | Realism | Note |
|---|---|---|---|---|---|---|---|---|
| 04 | text | PASS | PASS | PASS | PASS (agreed standing pose) | PASS | REVIEW | White flecks on the hoodie remain; phone covers only the edge of her eye; faint smile |
| 06 | pose 0.40 | PASS | PASS | PASS | PASS | PASS | PASS | Feet together, hand on hip, pool at upper left; she looks aside rather than down; legs foreshortened |
| 08 | pose 0.40 | PASS | PASS | PASS | PASS | REVIEW | PASS | Hips visible and eye contact restored; camera tilt only slight, not about 15 degrees |
| 11 | pose 0.40 | PASS | REVIEW | PASS | PASS | PASS | PASS | Barrier, car and pillar now match; body is no fuller than before |
| 12 | text | PASS | PASS | PASS | REVIEW | FAIL | PASS | Only slightly wider: hips partly visible, sun and lake placed better, but her head is about twice the reference size and she fills about 74 % of the frame height (reference 51 %, before 77 %); three-quarter face, not profile |

- **Agreed changes:** 04 regular-cut grey bikini bottoms, both feet down; 06, 08, 12 regular-cut bottoms; 11 arm relaxed.
- **04 was also run text-only** (not in the owner's list): its skeleton contains the lifted leg that was dropped.
- **Not isolated:** body wording, clothing and framing text changed together, so the body change cannot be credited to one phrase.
- **Proof:** sent jobs equal F05's except LoRA, strength, prompt and name; 04 and 12 were compared with F05's text-only job 01, with seed and size also differing. 0 unloaded LoRA keys, 0 out-of-memory errors.
- **Backup:** private HF `evaluation/phase9d_v2/`, 40 files verified, 0 bad. Sheets contain private references: never publish them.
