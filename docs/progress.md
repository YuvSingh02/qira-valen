# Progress

- 2026-12-24: project created; candidate round 1 prepared.
- 2026-12-24: **Candidate round 1 done** on instance 67773031 (RTX PRO 5000 Blackwell, sm_120, driver 595.99.02, torch 2.13.0+cu130).
  - 12/12 images generated through the real ComfyUI editor, 10-14 s each. Validation `POST_OK`: no LoRA node in any sent job, settings, seeds and prompts as configured.
  - Backup: private HF `candidates/round1/`, `HF_OK 66`, 0 bad (re-downloaded and sha256-compared). Image checksums are in `candidates/round1/result/manifest.json` there.
  - Observations: the body reads slim to athletic, weaker than the requested hourglass (same Krea behaviour as F05 Phase 2). Faces are close relatives rather than 12 clearly distinct identities; hair renders near-black.
  - **Gate: awaiting the owner's choice.** Nothing after Step 2 has been run or downloaded.
