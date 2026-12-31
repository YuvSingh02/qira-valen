**Rebuilding on a new GPU: start with `docs/RECOVERY.md`.** The notes below are history, newest last.

# Resume: Qira Valen

**Stage:** Step 3. 7 PASS images (batch 1). Provisional facial reference: `dataset/closeup_combo/D3D4.png` (private HF). The six dependants were rerun: 0 PASS (`docs/audit/batch1_fix_audit.md`). **Gate:** owner decides on a small soft-light set. No captioning, no training.

1. `git clone https://github.com/YuvSingh02/Qira-Valen.git /workspace/qira-valen`
2. `bash scripts/setup/setup_qira_krea.sh` (ends with `QIRA_SETUP_OK`)
3. `bash scripts/generation/run_candidates.sh` (ends with `QIRA_CANDIDATES_OK`)
4. Log in to Hugging Face yourself, then run `scripts/backup/hf_push_verify.py /workspace/qira-run/round1:candidates/round1`

The proven code comes from `YuvSingh02/AI-Character-Film-Studio` at `d07146c`, cloned with push disabled.
Images, evidence and later weights: private HF `yuvraj1205/qira-valen-private`. Nothing visual goes on GitHub.

## Latest state (2026-12-24, after soft-light set 1)

10 PASS images: 7 from batch 1 + EYES-CLOSED, THREE-QUARTER, QUIET-ANGER from `dataset/soft_set1`. Next needs owner approval: a larger indoor soft-light batch. No captioning or training is authorised.

## Latest state (2026-12-24, after soft-light set 2)

16 PASS images, listed in `configs/dataset_status.json`. Next needs owner approval: a close-up-heavy batch with new seeds for every image. No captioning or training is authorised.

## Latest state (2026-12-24, after soft-light set 3)

23 PASS images, listed in `configs/dataset_status.json`. Target 40-50. Next batch needs owner approval. No captioning or training is authorised.

## Latest state (2026-12-24, final dataset v1 frozen)

31 images in private HF `dataset/final_v1`, checksums in `configs/final_v1.sha256`. **Generation is finished.** Next gate: the owner approves the dataset, then captioning, then training.

## Latest state (2026-12-24, after the expression batch)

`final_v1` (31) is frozen and unchanged. `proposed_v2` (36 = V1 + 5 expressions) is in private HF `dataset/proposed_v2`, list in `configs/dataset_v2_proposed.json`. Next gate: the owner chooses V1 or V2. No captioning or training is authorised.

## Latest state (2026-12-24, captions done)

Final dataset: `dataset/final_v2` (36, frozen). Training pairs: `dataset/training_v2` (72 files). **Next gate: the owner approves training** with `configs/qira_krea2_lora.yaml`; steps in `docs/training_plan.md`. Nothing of the trainer is installed yet.

## Latest state (2026-12-24, LoRA training PAUSED at step 1500, evaluation done, waiting for the owner)

- Job `Q1r4V4l3n_krea2_v1` in AI Toolkit (`5686b55`), max 3000 steps, **must not pass 1500 without the owner's approval**. Pause and resume were proven first on a throwaway job (`docs/training_log.md`).
- Tools: `scripts/training/aitk.py` (ui, submit, pause, resume, stop, status, opt), `scripts/training/backup_watch.py` (every 250 steps: LoRA + optimizer + config + log + SHA256SUMS to private HF `training/Q1r4V4l3n_krea2_v1/step_NNNN`).
- To resume after approval on this box: stop ComfyUI, `aitk.py ui`, `aitk.py resume Q1r4V4l3n_krea2_v1`, then start `aitk.py pause NAME STEP PREVIEWS` and `backup_watch.py` again.
- To resume on a new box: install with F05's `install_ai_toolkit.sh`, restore `dataset/training_v2` and one `step_NNNN` folder into `ai-toolkit/output/<job name>/` (LoRA + `optimizer.pt`), check SHA256SUMS, submit the same config. It continues from the step in the LoRA's metadata.
- Not saved by AI Toolkit: random-number state and image order. A resumed run is a true continuation, but not bit-identical to an uninterrupted one. The learning rate is constant, so no scheduler state is lost.
- Evaluation: `bash scripts/evaluation/run_eval.sh` (checkpoints 750, 1000, 1250, 1500).
- Results: `docs/training_log.md`, `docs/audit/eval1_1500_audit.md`. Best so far: 1500. **Next gate: the owner decides on a small prompt/strength test, or on continuing to 3000.**
- Age and strength test done: use checkpoint 1500 at **0.80** with "25-year-old woman" (`docs/audit/eval2_age_strength_audit.md`). Training still paused at 1500.

## Latest state (2026-12-25, everything backed up, GPU instance stopped by the owner's order)

- Private HF holds all work: six resume states `training/Q1r4V4l3n_krea2_v1/step_0250` to `step_1500` (LoRA, optimizer, config, log, SHA256SUMS), `evaluation/eval1`, `evaluation/eval2_age_strength`, and leftovers in `final_backup/instance_67773031` (resume test, logs, AI Toolkit database, previews). `scripts/backup/find_unbacked.py` compared 2,862 working files by content hash: only ComfyUI-Manager's public download cache is not in the repo.
- Models are not backed up. They are public or gated downloads, pinned and hash-checked by the setup scripts.
- Vast.ai instance 67773031 is **stopped, not destroyed**. Its disk is kept and billed at USD 1.60 per day (figure shown by Vast.ai). A stopped instance can only restart when its GPU is free, so be ready to rebuild from the backup on another machine.
- After a restart: the tunnel address changes; start ComfyUI or `aitk.py ui` again. Do not resume training past 1500 without the owner's approval.
- Next decision: checkpoint 1500 at strength 0.80 with "25-year-old woman" is the current best.

## Latest state (2026-12-25, Phase 9D recreation done, waiting for the owner)

- 39 images (13 private references x checkpoints 1000, 1250, 1500 at 0.80 + Elusarca 0.60) on a new RTX 5070 Ti, instance 67897633. Report: `docs/audit/phase9d_recreation_audit.md`. **1500 is narrowly best; the checkpoints are very close.**
- To repeat on a new box: `setup_qira_krea.sh`, then `scripts/phase9d/chain.sh` (fetches and verifies inputs, runs, proves, builds sheets). It stops if results already exist.
- Backup: private HF `evaluation/phase9d_recreation/`, 249 files re-downloaded and sha256-verified, 0 bad. The sheets contain private references: never publish them.
- Instance 67897633 is running and billed until the owner stops it. Training is still paused at 1500. **Next gate: owner review.**

## Latest state (2026-12-25, Phase 9D revision 2: 5 images, waiting for the owner)

- 04, 06, 08, 11, 12 rerun at checkpoint 1500: `docs/audit/phase9d_v2_audit.md`. The other 8 prompts in `configs/phase9d_v2_prompts.json` are prepared, not run. Instance 67897633 is still running; training stays paused at 1500.

## Latest state (2026-12-25, body benchmark done, waiting for the owner)

- `docs/audit/body_benchmark.md`: 1.00 is closest to C5 but still slimmer and slightly older-looking than 0.80. Klein 9B is not downloaded, the dataset is unchanged, training stays paused at 1500. Instance 67897633 is still running.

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

Status 2026-12-26 (identity audit): 10 A, 21 B, 8 C of 39. Dataset files unchanged. Next: owner decides on the B images and on the reference plan before any new generation.

Status 2026-12-26 (final candidates): 37 images in `dataset/final_v2_candidates`, not captioned, not trained. Next: owner's review, then captions that name hairstyle and fringe.

Status 2026-12-26 (captions): `qira_v2/dataset/training_v2` (NOT the top-level `dataset/training_v2`, which is V1) has 36 verified pairs; config `configs/qira_v2_krea2_lora.yaml`. Next: owner approves training and a rented GPU with 32 GB or more. This 16 GB card cannot run it.

Status 2026-12-26 (recovery audit): everything needed is backed up and tested, see `docs/audit/recovery_audit.md`. Instance 67897633 may be destroyed by the owner.

Status 2026-12-29 (V2 trained): `Q1r4V4l3n_krea2_v2` stopped at 1500, all backed up, see `docs/audit/v2_training_log.md`. Trigger alone is weaker than V1. Next gate: owner approves the 88-image evaluation (`docs/audit/v1_vs_v2_eval_plan.md`). No further training.

Status 2026-12-29 (evaluation done): `docs/audit/v1_vs_v2_eval.md`. V2 wins hair and body; identity equal when hair is named, weaker when not. Next gate: owner decides whether V2 becomes the working LoRA. No further training.

Status 2026-12-29 (V2 Instagram test 1): 33 generations, 24 of 30 ready, `docs/audit/insta_v2_test1.md`. Next gate: owner's review. No training, nothing published.

Status 2026-12-29 (Post 01 Malibu): 7 of 8 slides pass, 04 is an alternate (no fisheye), `docs/audit/post01_malibu.md`. Private: `Instagram_Production/Post_01_Malibu/`. Next gate: owner decides on slide 04. Do not start Post 02, publish or train.

Status 2026-12-29 (Post 01 approved by the owner with the alternate selfie; Posts 02 to 08 produced): 56 slides selected, `docs/audit/posts02_08.md`. Private: `Instagram_Production/Post_02_...` to `Post_08_...`. Next gate: owner reviews. Do not publish or train.

Status 2026-12-30 (WAN 2.2 pilot 01): trained to 1,000 steps, `video/wan22/2026-12-30_pilot01_report.md`. Likeness partial, motion untested. Next gate: owner chooses a motion test or a longer pilot. No further training without approval.

Status 2026-12-30 (WAN pilot 01 checkpoint test): `video/wan22/2026-12-30_pilot01_checkpoint_test.md`. 1,000 slightly ahead of 750, motion stable, likeness and skin not good enough. Base model question solved. Next gate: owner decides on pilot 02. No training without approval.

Status 2026-12-30 (WAN pilot 02): prepared and speed-tested, `video/wan22/pilot02/README.md`. Full training about 4.8 h, about USD 3.15. Next gate: owner approves the cost.

Status 2026-12-30 (WAN pilot 02): trained to 3,000 steps, checkpoint 1,500 recommended, `video/wan22/pilot02/2026-12-30_pilot02_report.md`. Better than Pilot 01 in portraits and videos, likeness goal not reached. No further training without approval.

Status 2026-12-30 (WAN image-to-video): three tests prepared and checked, `video/wan22/i2v/README.md`. Nothing generated. Next gate: owner approves cost and clearing the 54 GB WAN text-to-video cache.

Status 2026-12-30 (WAN image-to-video test 1): three clips done, `video/wan22/i2v/2026-12-30_i2v_test1_report.md`. Skin and walking better than Pilot 02, likeness mixed, two clips get brighter and lose detail. Next gate: owner decides on the official-settings comparison. No training without approval.

Status 2026-12-30 (Blender motion reference): sunglasses clip done, `video/blender_sunglasses/README.md`. Next gate: owner approves preview and Wan Animate 2 cost (about USD 0.75-1.20).

Status 2026-12-30 (Wan Animate 2 test 1): preview done, `video/wan_animate2/2026-12-30_wan_animate2_test1_report.md`. Movement, hands and face good; start photo and one part of the Blender clip need repair. Next gate: owner approves repair, second preview and final 720x1280 clip. No training without approval.

Status 2026-12-30 (Wan Animate 2 test 2): `video/wan_animate2/2026-12-30_wan_animate2_test2_report.md`. Face drift mostly corrected, movement fixed. Open: hanging arms, reflection in one lens, tufts in the bangs. Next gate: owner approves one more preview. No training, no final render without approval.

Status 2026-12-30 (Wan Animate 2 test 3): `video/wan_animate2/2026-12-30_wan_animate2_test3_report.md`. Bangs, arms and lenses fixed. Next gate: owner approves the final 720x1280 render. No training without approval.

Status 2026-12-30 (final sunglasses video): done, `video/wan_animate2/2026-12-30_final_report.md`. Reusable steps: `video/wan_animate2/WORKFLOW.md`. Preview 3 kept as fallback. Next gate: owner reviews the video. No training without approval.

Status 2026-12-30 (10-second Stage A): done, `video/wan_animate2/2026-12-30_ten_second_stageA_report.md`. 30 FPS plus RIFE recommended, native 60 stutters. Next gate: owner approves Stage B (720x1280). No training without approval.

Status 2026-12-31 (10-second video): done, `video/wan_animate2/2026-12-31_ten_second_final_report.md`. Reusable steps and failed approaches: `video/wan_animate2/WORKFLOW.md`. Next gate: owner reviews the videos. No training without approval.

Status 2026-12-31 (GRWM Reel): movement test done, `video/grwm_reel/2026-12-31_motion_test_report.md`. Next gate: owner approves the rest of Stage A. No training without approval.

Status 2026-12-31 (GRWM Reel): Stage A complete, `video/grwm_reel/2026-12-31_stageA_report.md`. Next gate: owner reviews the low-resolution Reel and approves Stage B. No training without approval.

Status 2026-12-31 (GRWM Reel): Stage B complete, `video/grwm_reel/2026-12-31_stageB_final_report.md`. Final 30 and 60 FPS files delivered, private backup verified, nothing published. Next gate: owner reviews the Reel. No training without approval.
