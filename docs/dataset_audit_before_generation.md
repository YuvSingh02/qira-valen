# Audit before dataset generation (2026-12-24)

**Status: owner approved route A (private). Batch 1 was run on 2026-12-24, see `docs/audit/batch1_audit.md`. The text below is the audit as written before the run.**

## Master
- `master_QIRA_C5_final.png`: C5 with two local pixel repairs beside the hands (5,233 pixels, rows 1297-1439). Head and hair (rows 0-679): max difference 0 vs Q05. `configs/master.json`, private HF `master/`.
- `master_QIRA_C5_twin_krea_only.png`: same C5 proportions, original outfit, made only from Krea 2 pixels plus a geometric warp and shading. No FLUX model touched it. Head and hair: 0 difference vs Q05.

## Workflow
Base: Mick's CCC 4.01 as the F05 **Option A** copy (50 % PASS, the best full run of Mick's own prompts). Two values changed:

| Node | Change | Why |
|---|---|---|
| #535 LoadImage | `master_QIRA_C5.png` | new character |
| #3014 BEACH prompt | "swimwear, exposed skin" -> long-sleeved rash guard and swim leggings | no revealing clothing on a photorealistic person |

Unchanged: klein 9B FP8, qwen_3_8b_fp8mixed, flux2-vae, consistency LoRA 0.35, IdentityGuidance, guidance 4, euler, 20 steps, 1024x1024, all seeds (CLOSE-FRONT 2608003), STYLE text, empty CLOTHES. Seed 2608003 was chosen for F05; for Qira it is only a starting point.

**Preflight (real editor, nothing queued):** 749 API nodes (same as F05), 24 samplers, 24 saves, 0 problems. Mick's original CCC file: checksum OK.

**Reference chain, read from the job the editor would send:**
- Master only: T-POSE, CLOSE-FRONT, BACK-VIEW, SIDE-WALK, OFFICE, COFFEE, BED, DECKCHAIR
- Master + T-POSE: SKY-LOOKUP, HIGH-ANGLE, RUNNING, FLYING, FOREST, LOW-ANGLE, CANYON, FLYING-LAVA, NIGHTCLUB
- Master + CLOSE-FRONT: CLOSE-PROFILE, CLOSE-ANGRY, CLOSE-SAD, CLOSE-SMILE, PARK-SMOKE, BACKLIT
- Master + BACK-VIEW: BEACH

## F05 lessons that apply
| F05 finding | Rule for Qira |
|---|---|
| Strict PASS rate 46-52 % | 40-50 accepted images need roughly 85-105 generated, about 4 batches (F05: 10-12 min per batch on this GPU type) |
| CLOSE-FRONT quality carries into 6 other passes | audit T-POSE, CLOSE-FRONT, BACK-VIEW first; fix an anchor before expanding |
| Angry and sad aged the skin in both attempts | later batches: milder wording, soft light; keep only true PASS |
| "Low angle" wording never moved the camera | needs different wording; may stay a gap |
| Tiny faces in wide shots drift | keep the face at least mid-size |
| White tee in 15 of 32 | no single outfit above about 15 % of the final set |
| Running, club lighting aged the face (REJECT) | treat as high risk |

Batch 1 keeps Mick's prompts, so most images will show the master outfit. Only the best few of those will be kept; clothing variety comes from the targeted batches.

Verdicts: PASS / REVIEW / REJECT against the master, by eye with face crops; exact duplicates by decoded pixels, near duplicates by hash plus eye. Only PASS enters the set.

## Licence routes (from the F05 analysis of 2026-12-22; not legal advice)
| Route | Meaning |
|---|---|
| A. klein 9B, non-commercial | can start now; dataset, LoRA and images may not be monetised |
| B. klein 9B + BFL licence | commercial; Synthetic Data licence is "contact sales", price unknown; the CCC node ComfyUI-Flux2Klein-Enhancer is PolyForm Noncommercial and would also need replacing or permission |
| C. klein 4B (Apache 2.0) | commercial; must drop the 9B-only consistency LoRA and the Enhancer node, so it is no longer Mick's exact graph; quality untested; start from the Krea-only twin |
