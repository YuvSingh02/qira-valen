# Training plan: Q1r4V4l3n_krea2_v1 (NOT STARTED, needs the owner's approval)

Config: `configs/qira_krea2_lora.yaml`, a copy of F05's proven config. Changed: name, trigger, dataset folder (36 pairs), and the 3 preview prompts F05 kept after step 250 (instead of 7). A field-by-field comparison shows no other difference.

| Setting | Value (same as F05) |
|---|---|
| Trainer / base | Ostris AI Toolkit `5686b55` / Krea 2 Raw `6b0ece7` |
| Network | LoRA rank 32, alpha 32 |
| Steps / batch | 3000 / 1 |
| Learning rate / optimizer | 1e-4 / adamw8bit, weight decay 1e-4 |
| Resolutions | 512, 768, 1024 |
| Timesteps / caption dropout | linear / 0.05 |
| Checkpoints | every 250 steps, all 12 kept |
| Low VRAM | off (F05 peak: 27.95 GB of 48) |

Steps per image fall from about 97 (F05, 31 images) to about 83 (36 images), because the step count is unchanged.

## Before the first step (all need the approval)

1. Install AI Toolkit in its own venv (about 7-11 GB, F05 estimate).
2. Download Krea 2 Raw (26.28 GB) and the Qwen-Image VAE (0.25 GB), hash-verified. The text encoder is already on the box.
3. Re-hash all 72 training files, start through the AI Toolkit UI, compare the job it writes with this config, stop if anything else differs.
4. Check at step 250 that the first checkpoint loads in ComfyUI.

## Expected time and cost (estimate from F05's measured speed on the same GPU model)

About 2 h 10 min of steps (2.5-2.6 s each) + about 45 min of previews + 30-45 min of setup = **about 3.5-4 h, USD 2.60-2.90** at USD 0.734/h.

## After training

Evaluate the checkpoints, not only the last one: F05's best was step 1000, below Mick's 1250-2000 window.

Open risk Q-R1: the dataset was made with FLUX.2 Klein 9B (non-commercial). Private use only until this is resolved.
