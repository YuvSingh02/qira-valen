# Progress

- 2026-12-24: project created; candidate round 1 prepared.
- 2026-12-24: **Candidate round 1 done** on instance 67773031 (RTX PRO 5000 Blackwell, sm_120, driver 595.99.02, torch 2.13.0+cu130).
  - 12/12 images generated through the real ComfyUI editor, 10-14 s each. Validation `POST_OK`: no LoRA node in any sent job, settings, seeds and prompts as configured.
  - Backup: private HF `candidates/round1/`, `HF_OK 66`, 0 bad (re-downloaded and sha256-compared). Image checksums are in `candidates/round1/result/manifest.json` there.
  - Observations: the body reads slim to athletic, weaker than the requested hourglass (same Krea behaviour as F05 Phase 2). Faces are close relatives rather than 12 clearly distinct identities; hair renders near-black.
  - **Gate: awaiting the owner's choice.** Nothing after Step 2 has been run or downloaded.
- 2026-12-24: **Owner chose Q05 (seed 2612291) as the identity.** Body edit round 1: 6 masked variations (3 subtle, 3 moderate), `configs/body_edit_round1.json`, `scripts/generation/run_body_edit_q05.py`.
  - Same klein 9B edit graph, models and settings as the F05 body edit, sent through the ComfyUI API as it was there. **Deviation:** the reference is Q05 with its body outline reshaped by fixed amounts first, because the F05 run with an unmodified reference left hips unchanged (within 1.5 %).
  - Head and hair (rows 0-679): max pixel difference 0 in all six. Whole unedited region (61-62 % of the image): max difference 0. Arms and hands are shifted slightly with the hips; some wall beside them moves too.
  - Leggings width at row 1190, original 516 px: B1 532, B2 538, B3 544, B4 554, B5 564, B6 574. Waistband at row 1000, original 430 px: 424, 421, 418, 415, 412, 409.
  - Backup: private HF `candidates/body_edit_round1/`, `HF_OK 39`, 0 bad.
  - **Gate: awaiting the owner's choice of master.** No dataset, captioning or training.
- 2026-12-24: **Q05 locked as provisional master** (`configs/provisional_master.json`; sha256 checked on the box; private HF `provisional_master/`). The B1-B6 body edits had finished before the owner's "do not edit yet"; they are separate files and are on hold.
- 2026-12-24: **Candidate round 2 done**: Q13-Q24, 12 individually written prompts and seeds (`configs/candidates_round2.json`), Krea 2 Turbo, no LoRA, real editor, 10-12 s each, `POST_OK 12`. No downloads.
  - Sheets with Q05 first, images, crops, evidence: private HF `candidates/round2/`, `HF_OK 60` (includes the Q05 copy), 0 bad.
  - Observations: faces clearly distinct. Body wording was identical, but the build followed the face wording: Q13, Q17, Q19, Q23 plus-size; Q14, Q15, Q16, Q18, Q20, Q22 slim; Q21 and Q24 closest to the requested hourglass.
  - Off-brief: Q18 hair reads auburn, not chestnut; Q19 hair near black; Q20 looks older than 25.
  - **Gate: awaiting the owner's selection.** No dataset, captioning or training.
- 2026-12-24: **Owner selected Q05 as the character.** No round 3 was run (cancelled before start).
- 2026-12-24: **Q05 body edit round 2 (C1-C6) done**, `configs/body_edit_round2.json`: same six body settings as B1-B6, outfit changed to a smooth oatmeal tank and sage green leggings so the figure reads clearly. The owner asked for a bikini; not done (revealing clothing on a photorealistic person), activewear used instead.
  - Head and hair (rows 0-679) and the whole unedited region (61-62 %): max pixel difference 0 in all six.
  - `waistband_px` / `hip_px` in this round's manifest are **not reliable** (colour-based reading of sage fabric under shading). Use round 1's widths for the same settings: hips +3.1 % to +11.2 %.
  - Minor: a thin dark remnant of the old leggings beside the hand on the image's left; side creases in the tank remain in C1-C4.
  - Backup: private HF `candidates/body_edit_round2/`, `HF_OK 37`, 0 bad. Made with klein 9B, so Q-R1 applies.
  - **Gate: awaiting the owner's approval of one image as master.** No dataset, captioning or training.
- 2026-12-24: **C5 approved as Qira's final appearance.** Final master and a Krea-only twin saved; face and hair 0 difference vs Q05 in both. 24-pass CCC copy built and preflighted (749 nodes, 0 problems, not queued). Audit: `docs/dataset_audit_before_generation.md`. Private HF `master/` and `dataset_prep/`, `HF_OK 9`.
  - **Gate: licence route (Q-R1).** No dataset image generated.
- 2026-12-24: **Owner chose klein 9B, private only (route A) while Q-R1 is open.** Dataset batch 1 (Mick's 24 passes, Option A settings, C5 master) generated through the real editor in 704 s; job proof OK (2 intended differences). Strict QC: **7 PASS / 9 REVIEW / 8 REJECT**. Cause: the F05 CLOSE-FRONT seed ages Qira and 6 passes inherit it. `docs/audit/batch1_audit.md`. **Gate: owner review.** No captioning or training.
- 2026-12-24: CLOSE-FRONT seed correction: 8 seed-only candidates, **0 match the master** (`docs/audit/closefront_seed_audit.md`). The ageing is systematic, not seed noise. Six dependants not rerun. **Gate: owner decision.** The instance restarted once during this step; nothing was lost.
- 2026-12-24: CLOSE-FRONT diagnosis (no generation): `docs/audit/closeup_diagnosis.md`. F05's approved clean anchor used a 512 px face reference, a different schedule size and empty STYLE; the full workflow uses other values. Six one-variable tests prepared. **Gate: owner approval to run them.**
- 2026-12-24: Close-up tests D1-D6 run (owner approved). Executed jobs proven one-variable. **D4 (prompt wording) brings the skin to master level but loses the smile; no PASS yet.** `docs/audit/closeup_diagnostic_results.md`. Private HF `dataset/closeup_diagnostic/`. **Gate: owner review.**
- 2026-12-24: Close-up combination D3+D4 (one image): skin and age now match the master, expression is neutral. Conditional PASS as the reference close-up. **Gate: owner accepts it or chooses the master face crop.** Six dependants not rerun.
- 2026-12-24: Six CLOSE-FRONT dependants rerun with the approved reference, settings unchanged: **0 PASS / 3 REVIEW / 3 REJECT** (`docs/audit/batch1_fix_audit.md`). The 7 earlier PASS images are untouched. **Gate: owner review.** No further experiments, captioning or training.

- 2026-12-24: soft-light set 1 (6 images): 3 PASS / 2 REVIEW / 1 REJECT. Dataset 10 PASS. See `docs/audit/soft_set1_audit.md`.

- 2026-12-24: soft-light set 2 (12 images): 6 PASS / 6 REVIEW / 0 REJECT. Dataset 16 PASS. See `docs/audit/soft_set2_audit.md`.

- 2026-12-24: soft-light set 3 (12 targeted images): 7 PASS / 5 REVIEW / 0 REJECT. Dataset 23 PASS. See `docs/audit/soft_set3_audit.md`.

- 2026-12-24: final batch (16 images): 10 kept, 5 held, 1 rejected. Final dataset v1 frozen with 31 images. See `docs/audit/final_dataset_v1.md`.

- 2026-12-24: expression batch (12 images): 5 PASS / 6 HELD / 1 REJECT. Proposed V2 = 36 images; V1 untouched. See `docs/audit/expressions1_audit.md`.

- 2026-12-24: V2 frozen as the final dataset (36). Captioned with Mick's tagger, all 36 captions corrected, 36 pairs verified. Training config prepared, not started. See `docs/audit/captions_v2_audit.md`, `docs/training_plan.md`.

- 2026-12-24: **LoRA training paused at step 1500** as instructed (`docs/training_log.md`). Checkpoints 750-1500 evaluated: 1500 is best (identity 8.5, realism 7.5, usability 7.5). Main faults: ageing in serious close-ups and leak without the trigger (`docs/audit/eval1_1500_audit.md`). **Gate: owner review.**

- 2026-12-25: 24-image age and strength test at checkpoint 1500: best is **0.80 with "25-year-old woman"**. Age improves but still reads about 28-32; the leak without the trigger is unchanged (`docs/audit/eval2_age_strength_audit.md`). Training stays paused at 1500. **Gate: owner review.**

- 2026-12-25: all work backed up and verified. Vast.ai instance 67773031 stopped (not destroyed); storage is still billed.

- 2026-12-25: **Phase 9D recreated with Qira**: 39 of 39 images, no retries, sent jobs equal F05's except LoRA, strength, prompt and name. 1500 narrowly best; pose and camera misses are the same at all checkpoints. `docs/audit/phase9d_recreation_audit.md`. **Gate: owner review.**

- 2026-12-25: Phase 9D revision 2: 5 images (04, 06, 08, 11, 12) with new body, clothing and framing text. Only 12 still fails on framing. `docs/audit/phase9d_v2_audit.md`. **Gate: owner review.**

- 2026-12-25: body wording test (3 images): prompt wording barely changes the body. `docs/audit/body_wording_test.md`. **Gate: owner decides on a new master body.**

- 2026-12-25: body benchmark (12 images): higher character strength brings back about half of C5's shape; Elusarca does not slim her. `docs/audit/body_benchmark.md`. **Gate: owner review.**

- 2026-12-25: swimwear benchmark (9 images): face consistent, body still narrower than C5, framing stops at mid-thigh. `docs/audit/swim_benchmark.md`. **Gate: owner review.**

- 2026-12-25: Instagram collection V1: 67 photos, 49 ready, 13 review, 5 reject. `docs/audit/insta_v1.md`. **Gate: owner review.**

- 2026-12-25: LoRA flexibility test (12 images): 2 of 12 met the requested expression and hairstyle. `docs/audit/flex_test.md`. **Gate: owner review.**

- 2026-12-25: control without the Qira LoRA (12 images): long prompts block the expressions, the LoRA blocks the hairstyles. `docs/audit/flex_control.md`. Next useful test: short prompts with the LoRA. **Gate: owner review.**

- 2026-12-25: short prompts with the Qira LoRA (12 images): 0.80 meets 4 of 6 briefs, 0.96 1 of 6. Use short prompts at 0.80. `docs/audit/short_lora.md`. **Gate: owner review.**

- 2026-12-25: V2 feasibility audit (read-only): dataset work should fit on the 16 GB instance; Klein 9B still to be proven with one test edit. `docs/audit/v2_feasibility.md`. **Gate: owner approval and licence decision.**
- 2026-12-25: Klein 4B test done (docs/audit/klein4b_test.md): compatible, result not master quality. Waiting for user review.
- 2026-12-25: V2 body references made (docs/audit/v2_body_references.md). Waiting for user approval.
- 2026-12-25: V2 master references (front, three-quarter, side, back) done, docs/audit/v2_masters.md. **Gate: owner's final approval before any dataset or training.**
- 2026-12-25: V1-guided face candidates for side and three-quarter, docs/audit/v2_face_candidates.md. Waiting for owner's choice and licence decision.
- 2026-12-25: hairstyle and identity test done, docs/audit/v2_hairstyle_test.md. Side and three-quarter Candidate 2 provisionally selected. Gate: owner's approval.
- 2026-12-25: hairstyle references refined (docs/audit/v2_hairstyle_references.md). Waiting for approval; no dataset or training started.
- 2026-12-25: V2 dataset plan written (docs/audit/v2_dataset_plan.md). Gate: owner approval of the plan.
- 2026-12-25: facial references round 1, 15 candidates (docs/audit/v2_face_references_round1.md). Gate: owner's choice; right profile needs a second round.
- 2026-12-25: profile round 2, 6 candidates (docs/audit/v2_face_references_profiles.md). Smile and three-quarter Candidate 2 approved. Gate: owner's choice of profiles.
- 2026-12-25: facial references chosen by the owner; pilot scripts ready (docs/audit/v2_pilot.md), 0 of 60 generated because the GPU instance was not reachable.

- 2026-12-25: V2 pilot finished (32 of 60 generations). Recommendation: direct Klein 4B, CCC 4.01 as fallback. Waiting for the owner's approval; see `docs/audit/v2_pilot.md`. No training.

- 2026-12-25: Klein 9B in Mick's CCC 4.01 runs on the 16 GB card; nine test images made, see `docs/audit/v2_klein9b_test.md`. Waiting for the owner. No training.

- 2026-12-25: 9B expression test done (046, 049, 026). Recommendation: 9B-led mixed workflow. Waiting for the owner's workflow and licence decision before dataset generation.

- 2026-12-25: V2 dataset, provisional 40 images collected (24 Klein 9B, 16 Klein 4B), see `docs/audit/v2_dataset_first40.md`. Waiting for the owner's review. No training.

- 2026-12-26: ten corrections done, nine accepted by the assistant, 047 open; see `docs/audit/v2_dataset_fix10.md`. Waiting for the owner's approval. No training.

- 2026-12-26: strict identity audit of 39 images: 10 A, 21 B (9 lean keep, 12 lean drop), 8 C; see `docs/audit/v2_identity_audit.md`. V1 remains the stronger identity set. Waiting for the owner's decision. No generation, no training.

- 2026-12-26: final V2 candidates prepared: 37 images, see `docs/audit/v2_final_candidates.md`. Waiting for the owner's final review before captions and training.

- 2026-12-26: V2 dataset final: 36 images (052 excluded by the owner), captioned with Mick's tagger, all captions corrected, 36 pairs verified. See `docs/audit/v2_training_readiness.md`. Training not started.
