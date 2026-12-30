# WAN 2.2 pilot 01: Qira V2 character LoRA (2026-12-30 UTC)

**Result: trained to 1,000 steps without errors. The likeness is only partly there. Not ready for video production. No video has been made or judged.**

## What ran
| | |
|---|---|
| GPU | RTX 6000 Ada 48 GB, Vast.ai 68792158 |
| Dataset | approved V2 set, 36 pairs, fingerprint `ace0c213...` checked before the run and on the copy |
| Settings | `train.yaml`, unchanged: 512 px, rank 32, LR 1e-4, batch 1, 1,000 steps, high and low noise alternating every 10 steps |
| AI Toolkit | `5686b55461cec35efbb7a7cec601df99f327076e`, torch 2.13.0 |
| Base weights | Comfy-Org `wan2.2_t2v_high/low_noise_14B_fp8_scaled`, then 4-bit with ostris' accuracy adapter (repo `daf7bdfa...`) |
| Training | about 2.2 s/step, 15.6 GB peak VRAM (sampled every 10 s), 86 C highest GPU temperature |
| Time | 23:35 to about 01:05 UTC with review, two failed launches, training, previews and backup |
| Cost | about USD 1.00 at USD 0.662/h, storage and bandwidth not included |

**Base weights differ from the name in `train.yaml`.** The config names `ai-toolkit/Wan2.2-T2V-A14B-Diffusers-bf16`, but this toolkit prefers Comfy's 8-bit files for that name. The effect should be small because the weights are cut to 4 bits anyway; not measured. `use_comfy_weights: false` under `model_kwargs` turns it off.

## Problems found and fixed
1. `launch.sh` pointed to a Python without torch. Now uses the AI Toolkit environment, and checks for 90 GB free disk.
2. Attempt 0: out of memory while caching captions. Attempt 1: `Couldn't swap QLinear.weight` at the same stage. Cause: the toolkit tracks gradients for WAN's text encoder while caching captions. The second error was reproduced on the text encoder alone and went away without gradients. `run_wan.py` fixes both in memory; toolkit files are not edited. No training step ran in either attempt. Both logs are in the backup.
3. Correction: caption dropout (5%) works. An early note in the chat said it had no effect; the toolkit caches a blank caption for it.

## Loss
Mean per 250 steps: 0.134, 0.119, 0.138, 0.109. All values finite. Loss does not show likeness.

## Likeness (two still previews per step, same seeds)
Distance to the approved V2 master, lower is closer. A rough guide with about 0.05 noise; two pictures are too few for a firm ranking.

| Step | Serious portrait | Laughing, ponytail |
|---|---|---|
| 0 (LoRA not trained yet) | 0.55 | 0.57 |
| 250 | 0.59 | 0.50 |
| 500 | 0.59 | 0.51 |
| 750 | **0.39** | 0.59 |
| 1000 | 0.42 | 0.53 |

- Serious portrait: from step 750 the face shape is close to Qira. She looks older than 25.
- Laughing: a similar type of woman, not clearly Qira, at any step.
- Bangs are blunt and straight, not parted curtain bangs. Eyes are blue-green rather than hazel-green.
- Ponytail, waves and expressions follow the prompt.
- 750 and 1000 cannot be separated on this evidence.

Likely reasons, not proven: each of the two experts got only about 500 steps, and 512 px holds little facial detail.

## Checkpoints
Private: `yuvraj1205/qira-valen-private`, `qira_v2/video/wan22/pilot01/`, with optimizer, config, samples, review and logs. Every file compared by hash. High and low files of the same step belong together. The files without a number are step 1,000.

| Step | High noise sha256 | Low noise sha256 |
|---|---|---|
| 250 | `2920619e348f6cda...` | `10aca3bc6afc4af0...` |
| 500 | `251a40cbd6efdd7b...` | `6079c062da276ab0...` |
| 750 | `bca1433693dbb8db...` | `823a224e12b8f5aa...` |
| 1000 | `487f1b7d5e605e9f...` | `3a1c692cfcf1cb7b...` |

Full hashes: `SHA256SUMS` in the backup. Each file: 800 tensors, all non-zero, no invalid values.

## Krea pipeline
Both Krea LoRA files have the same hashes as before, the toolkit checkout has no changes, and its output folder still holds only the V2 Krea run.

## Not done
- No motion test: no head turn, no walking shot, no comparison with base WAN video.
- The dataset contains FLUX.2 Klein 9B output, so this LoRA is private and non-commercial, like Krea V2.

## Options for the owner
1. Short motion test of steps 750 and 1000 first.
2. Pilot 02 with 768 px and about 3,000 steps (about 1,500 per expert). Needs approval.
