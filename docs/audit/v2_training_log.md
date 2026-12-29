# Training log: Q1r4V4l3n_krea2_v2 (2026-12-29)

**Stopped at step 1500. Do not continue without the owner's approval.** Private, non-commercial (dataset contains FLUX.2 Klein 9B output).

| | V2 | V1 |
|---|---|---|
| GPU | RTX 6000 Ada 48 GB, Vast.ai 68792158 | RTX PRO 5000 |
| Dataset | `qira_v2/dataset/training_v2`, 36 pairs, fingerprint `ace0c213...` checked twice | 36 pairs |
| Settings changed | name, folder, step limit 1501 passes (0 to 1500, same end point as V1) | - |
| Start | fresh, no earlier weights | fresh |
| Job start / stop (UTC) | 17:43:16 / 20:04:49 | 21:20:26 / 22:48:28 |
| Speed | 4.0 to 4.2 s/step | 2.58 s/step |
| Peak VRAM (every 10 s) | 25,197 MiB | 24,589 MiB |
| Highest GPU temperature | 83 C | - |
| Mean loss per 250 steps | 0.160 0.157 0.173 0.155 0.138 0.165 | 0.187 0.152 0.173 0.179 0.154 0.165 |
| Errors, NaN, out of memory | none | none |
| Optimizer counter, learning rate | 1501, 1e-4 | 1501, 1e-4 |

Checkpoints 250 to 1500 with optimizer, config and log: private `training/Q1r4V4l3n_krea2_v2/step_NNNN`, 6 x 5 files verified. Previews, monitor, logs: `.../logs`, 63 files. All 93 files compared by hash with the remote record: 0 bad. V1's 81 files are unchanged in number and were not written to.

## Finding: identity is weaker when neither gender nor hair is named

Same three preview prompts and seeds as V1. They contain the trigger but no "woman" and no hair.

- White T-shirt prompt: V1 shows Qira from step 500. V2 shows a man at 500, 1000, 1250 and 1500, a woman only at 750.
- Angry close-up: V2 moves towards Qira's face and eyes, but with sleek tied-back hair and no bangs at every step.
- No clear improvement between 1000 and 1500.

Captions: neither set says "woman"; both use "she/her" in all 36. Hair is named in 36 of 36 V2 captions, 2 of 36 V1 captions. Likely, not proven: V2 learned her hair, and part of her look, as something the words ask for, so the trigger carries less on its own. V1's trigger brought the hair along, which is also why V1 resisted other hairstyles. More varied images may add to it.

Not yet known: whether V2 is as good as or better than V1 with "a 25-year-old woman" and the hairstyle in the prompt. That is what the evaluation tests. More steps alone may not fix the trigger; loss does not show it either way.

**Correction after the evaluation (`v1_vs_v2_eval.md`):** V1 also gives a man from the trigger alone on new prompts at 0.80, so this is not specific to V2.

## Cost

Billing counted from 17:04 UTC at USD 0.662/h: about USD 1.99 to the end of training (setup 0.43, training 1.56), storage and bandwidth charges not included.
