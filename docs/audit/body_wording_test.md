# Body wording test (2026-12-25)

3 images, checkpoint 1500 @ 0.80 + Elusarca 0.60, seed 2612291, C5's outfit and pose. Proof: only the body sentence differs. Prompts: `configs/body_wording_test.json`.

**Result: wording barely changes her body at these settings.** Face unchanged.

| | Bust / waist | Hips / waist |
|---|---|---|
| C5 master | 1.25 | 1.61 |
| A current wording | 1.14 | 1.47 |
| B fuller | 1.13 | 1.45 |
| C fullest | 1.19 | 1.47 |

Widths were read by eye from the sheet (garment edges, about +/- 3 %), one seed. All three are less curvy than C5. Likely cause: the LoRA's learned body outweighs the prompt; the Krea base model or Elusarca may also contribute. Not isolated.
Backup: private HF `evaluation/body_wording_test/`, 14 files verified. **Gate: owner decides on a new master body before any dataset or training work.**
