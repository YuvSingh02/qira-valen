# Why Qira's CLOSE-FRONT looks older (2026-12-24, nothing generated)

> Superseded in part: D1-D6 were run. The prompt wording, not the face reference size, is the main cause. See `closeup_diagnostic_results.md`.

**Ruled out: the seed** (9 seeds, same result). Same pass, same wiring and same models as F05 Option A.

## Main evidence: F05 had the same fault, and one clean version
| F05 run, both seed 2608003 | Face reference | Schedule size | STYLE | Skin |
|---|---|---|---|---|
| Standalone anchor test (the version the owner approved) | 512 px | 1248x832 | empty | clean, closest to master |
| Full workflow (Option A) | 1024 px | 1088x1440 | "natural human skin texture ..." | freckled, rougher |

The standalone script used the values *saved* in the nodes. In the full workflow those inputs are *linked*, so #562 gets 1024 from ResolutionSelector #2903, and the scheduler gets the size of the master. The approved clean anchor was therefore never what the full workflow produced. Both runs were on the same GPU type.

## Measurements on Qira
- Crop from the master (#537): 416 px. Fed to the model at 1024 px: enlarged 2.46x, so soft, with no real pore detail.
- Her face is about 200 px wide in the master and about 500 px in the close-up (by eye): the model must invent the skin detail.
- Cheek mottling index: master 4.5-5.5; batch 1 close-up 10.1-10.3; the 8 seeds 5.8-10.0. Rough guide only: the master's softness lowers its value.
- IdentityGuidance blends by position. Its latent is the whole head-to-thigh master, squashed to 1:1. In a close-up her tank top and leggings lie over her cheeks and chin (`diagnosis.jpg`, private HF).

## Suspects, by strength of evidence
1. Face reference size (1024 vs 512) - differs between the clean and the freckled F05 run.
2. Noise schedule size - also differs; 1088x1440 is 1.5x the output area.
3. STYLE text - also differs, but F05 Option C removed the skin phrase and close-ups changed only 2-3 levels, so probably minor.
4. Prompt wording "Extreme close-up", "face visible in detail" - asks for detail that is not in the reference.
5. IdentityGuidance misplacement - wrong in principle, but F05's passing pilot close-ups had it too, so it may be harmless.
6. Consistency LoRA strength - 0.35 in every F05 run; never tested.

Not proven until tested. Effects may also combine.

## Proposed test: `configs/closeup_diagnostic.json`
Six images, seed 2608003, control = the existing batch 1 image. Each changes one node, only inside a reduced copy of the CLOSE-FRONT job. `run_closeup_diagnostic.py` checks this and generates only with `--run`.
