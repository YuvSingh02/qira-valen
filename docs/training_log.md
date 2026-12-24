# Training log: Q1r4V4l3n_krea2_v1 (2026-12-24)

**Paused at step 1500 of 3000. Do not continue without the owner's approval.** Private, licence Q-R1 open (the dataset was made with FLUX.2 Klein 9B, non-commercial).

## Before training
- 72 dataset files re-hashed against `configs/final_v2*.sha256`: OK. Exactly one leading trigger in all 36 captions. Image 04's frog is real; caption unchanged.
- AI Toolkit `5686b55`, torch 2.13.0 cu130, RTX PRO 5000 Blackwell. Krea-2-Raw @ `6b0ece7` and Qwen-Image VAE @ `75e0b4b` hash-verified (3/3). The first download attempt got a 401; the same login worked on the retry (cause not identified).
- Pause/resume proof on a throwaway job: stopped at 10, "Found step 10 in metadata", optimizer loaded, no repeated baseline. Optimizer update counter 11 before the pause, 32 at step 30 (= 11 + 21; the saved step is repeated once).

## Run
| | |
|---|---|
| Start / pause (UTC) | 21:20:26 / 22:48:28 |
| Speed | 2.58 s/step (steps 250-1500, previews removed), 69.6 s per preview image |
| Peak VRAM | 24,589 MiB (sampled every 10 s), Low VRAM off |
| Errors, OOM, NaN | none |
| Paused state | checkpoint 1500, last logged step 1500, no later checkpoint, optimizer counter 1501, LR 1e-4 |
| Checkpoints | 250, 500, 750, 1000, 1250, 1500 (228,587,792 B each) + optimizer for each |
| Backup | private HF `training/Q1r4V4l3n_krea2_v1/step_NNNN`, 6 x `HF_OK 5` |
| ComfyUI compatibility | PASS at step 250 |

Preserved: LoRA, optimizer, global step, config, log. Learning rate is constant, so there is no scheduler state to lose. Not saved by the trainer: random-number state and image order.
