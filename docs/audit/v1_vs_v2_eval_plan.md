# V1 vs V2: evaluation plan

**Plan only. No image has been made; waiting for the owner's approval.** Prompts, seeds and settings: `configs/v1_vs_v2_eval.json`.

## Set-up

- V1 step 1500 against V2 step 1500. Same step, trainer, settings and trigger; only the 36 images and captions differ.
- Every prompt runs on both with the **same two new seeds** (410711, 410712), same Krea 2 Turbo model, Mick's workflow, 8 steps, 1024 x 1280, no style LoRA.
- 17 new prompts plus 2 leak checks. None was used before or is in either dataset; places and outfits are new.
- Strength 0.80 for everything (V1's best for faces). Body prompts also at 0.96 (V1's best for bodies).
- **88 images.** Every image is kept and shown, failures included. No rerolls.

## What is measured

| Group | Prompts | Question |
|---|---|---|
| Identity | 6 | Same woman with signature hair, expressions, three-quarter and profile? Does the trigger alone, without "woman" or hair, still give her (added after the training previews)? |
| Hair | 5 | Straight, ponytail, bun and wet hair on request, with the face unchanged? What hair appears when none is named? |
| Body | 4 | Approved proportions **without any body words in the prompt**? |
| Flexibility | 2 | Night flash; does royal blue or a grey wall appear unasked? |
| Leak | 2 | Do other women turn into Qira? |

## Scoring

1. **Blind:** pairs are shown as A and B in random order. The owner picks first, the key is opened after.
2. **Measured:** face distance to the approved references, using two reference sets (V1 C5 master and V2 wavy master) so neither LoRA is favoured by its own reference. Body width ratios for front and side views.
3. **Checked by eye:** age look, requested hair and expression present or not, hands and artefacts.

## Decision rule, fixed in advance

- **V2 replaces V1** only if it wins hair and body, and its identity on signature-hair prompts is not worse than V1.
- If identity is worse: compare V2 steps 1000 and 1250 on the five identity prompts (20 images) before considering more steps.
- Training past 1,500 is suggested only if V2 looks undertrained, not merely different.

## Known bias

- V2 captions name hairstyle and bangs, V1's did not. Naming hair therefore suits V2; prompt 10 leaves hair out for this reason.
- 0.80 and 0.96 were tuned on V1. If V2 loses narrowly, 0.90 is worth one small check.
- Two seeds per prompt show clear differences, not small ones.
- The training previews are not used for the decision; they use the base model's Raw version and other settings.

## Cost

About 19 GB of extra downloads (Krea 2 Turbo, its text encoder and VAE) and ComfyUI. Estimate: 15 minutes of setup and 20 to 30 minutes of images, about $0.40 to $0.50 on the current GPU at $0.662/h.
