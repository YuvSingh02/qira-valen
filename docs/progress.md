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
