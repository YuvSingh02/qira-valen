# Qira V2: feasibility audit of the 16 GB instance (2026-12-25)

Read-only. Nothing downloaded, generated, changed or rented. **Verdict: dataset preparation should fit on instance 67897633, but Klein 9B has never run on it. Prove it with one test edit first. Gate: owner approval, including the licence question.**

## Instance
| Item | Measured |
|---|---|
| GPU | RTX 5070 Ti, 16,303 MiB, 15,222 MiB free |
| RAM | host 31 GiB, but this container is limited to **22.8 GB, no swap** |
| Disk | 134 GB, 96 GB free |
| Software | ComfyUI v0.28.2 (the CCC pin), torch 2.13.0+cu130, dynamic VRAM offloading active |
| Price | USD 0.227/h |

**Installed:** Krea 2 Turbo FP8 (13.14 GB), its text encoder (5.24 GB) and VAE, Qira LoRAs 1000/1250/1500, Elusarca, pose LoRA. All Mick workflow files including CCC 4.01 are on disk. **Missing:** every Klein file and five node packs CCC needs (KJNodes, Easy-Use, Flux2Klein-Enhancer, Impact-Pack, WAS suite).

## Klein 9B on 16 GB
- FP8: model 9.43 GB, text encoder 8.66 GB, VAE 0.34 GB, consistency LoRA 0.33 GB = **18.77 GB**. Text encoder and model run one after the other, so each fits in 15.2 GB; about 5 GB stays free for the image and references.
- Precedent on this box: Krea (18.64 GB of files, 13.14 GB model) ran 100+ images with offloading, 0 out-of-memory errors.
- Tightest resource: RAM. 18.8 GB of files against a 22.8 GB limit without swap. A second idle ComfyUI from the rental template holds 1.1 GB.
- Fallbacks if FP8 fails: smaller batches or low-VRAM mode, then NVFP4 or GGUF (lower quality, new download, GGUF needs one more node pack).
- **Not tested; the earlier Klein runs used 48 GB cards.**

## Estimates
- Download 18.77 GB: about 6 min at the listed 444 Mbps, realistically 10-20 min. Access to the gated FP8 repository was checked: OK.
- V1 speed: 82 dataset images in 2,323 s = 28 s each on an RTX PRO 5000. Krea is roughly 2x slower per step and pixel here, so plan 1-2 min per Klein image.
- V1 yield: about 44 % (38 of 82 kept at first review). For 30-35 new images plan 70-100 generations: 1.2-3.3 h, **about USD 0.30-0.75**, plus setup and review time.

## Masked body edit with exact face and hair
- **Face: yes.** Original pixels are pasted back; C1-C6 measured 0 difference in the head and hair area (rows 0-679).
- **Hair: exact except possibly the tips.** They lie over the tank top; changing it to a bikini means repainting skin between the strands. Needs a hair mask; a thin blended edge there is likely.
- **Only in the front master.** Side, rear, three-quarter, new hairstyles and expressions are new images: likeness must be checked by eye and cannot be pixel-exact.
- Prompt wording alone did not widen the hips (within 1.5 % on F05). The outline must be reshaped first, as for C5 (strongest so far: +11.2 % hip width). Larger changes also move the arms and are untested.
- Cup size cannot be measured from an image; use bust/waist and hips/waist ratios.

## Design points for V2
- Clear reuse candidates: the 9 V1 close-ups (qira_07, 08, 10, 16, 17, 18, 19, 25, 33), tightly cropped. The 27 medium and full images show the old body and would teach both shapes; use only face crops of them, if any.
- C5 never shows her bare forehead. Approve one forehead-visible face reference before making tied-back or straight styles, otherwise each image invents its own.
- Captions must name the hairstyle; V1 left it out by rule.
- The eye roll is a base-model limit; do not spend dataset images on it.
- V1 stays untouched: V2 needs its own folders and trigger word.
- V1 training peaked at 24.6 GB, so training needs a 32 GB or larger GPU; not this one.

## Open risk
**Q-R1:** Klein 9B is under a non-commercial licence, and one CCC node (Flux2Klein-Enhancer) is PolyForm Noncommercial. A V2 dataset and LoRA made this way inherit the conflict with a monetised Instagram account. Same for V1.
