# Body-proportion benchmark (2026-12-25)

12 images: checkpoint 1500 at 0.80, 0.96, 1.00 without Elusarca, plus 0.80 with Elusarca 0.60; seeds 2612291, 2612301, 2612311. One prompt for all (`configs/body_benchmark.json`). No earlier image could be reused as a control because the body text is new. **Gate: owner review.**

| Setting | Bust / waist, mean (3 seeds) | Hips / waist, mean (3 seeds) |
|---|---|---|
| C5 master | 1.25 | 1.55 |
| 0.80 | 1.17 (1.15, 1.18, 1.17) | 1.39 (1.36, 1.41, 1.40) |
| 0.96 | 1.20 (1.21, 1.20, 1.18) | 1.43 (1.40, 1.45, 1.45) |
| **1.00** | **1.21** (1.23, 1.21, 1.19) | **1.47** (1.48, 1.47, 1.46) |
| 0.80 + Elusarca 0.60 | 1.18 (1.20, 1.18, 1.16) | 1.43 (1.45, 1.42, 1.41) |

## Findings
- **Character strength matters.** Both ratios rise from 0.80 to 0.96 to 1.00 in all three seeds. 1.00 closes about half of the gap to C5, not all of it.
- **Elusarca is not what makes her slimmer.** Bust / waist changes by +0.01 on average, with mixed signs; hips / waist by +0.04, mostly from one seed.
- **The rest of the gap is not explained by these two settings.** The learned body, the base model, the prompt or 8-step sampling may contribute; not isolated.
- **Visual review (one reviewer):** identity 8.5 at 0.80, 9 at 0.96 and 1.00. Apparent age about 28-31 at 0.80 and 30-33 at 1.00, with firmer lines under the eyes in seeds 1 and 3. Skin realistic in all; Elusarca adds a little more texture. No anatomy faults seen; hands are partly cropped.

## Measurement
Garment edges traced on the 720 x 960 sheet panels. Bust = widest visible tank row, waist = narrowest row, hips = mean of rows 145-165 px below the waist (above the hands). The first automatic pass followed the arm in C5 and three seed-1 panels; those edges were re-traced in hand-set windows and checked on overlays. Expect roughly +/- 0.03 per value. These are silhouette widths: they do not capture bust projection or give a bra size. They replace the by-eye ratios in `body_wording_test.md`.

Proof: within each graph only strength and seed differ. 0 unloaded LoRA keys. Backup: private HF `evaluation/body_benchmark/`, 45 files verified, 0 bad.
