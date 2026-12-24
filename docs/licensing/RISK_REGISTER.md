# Licensing risk register: Qira Valen

The F05 register is kept unchanged in `docs/upstream/RISK_REGISTER_F05_project.md`.

## Q-R1: FLUX.2 [klein] 9B used for the Qira dataset (OPEN; owner decision 2026-12-24: proceed, PRIVATE and non-commercial only)
- The proven CCC 4.01 workflow generates the dataset with FLUX.2 klein 9B, under a non-commercial licence. Qira is intended for a premium Instagram account, so this conflicts with the intended use.
- F05 routes: B, a BFL licence in writing; C, Apache-2.0 Klein 4B. Details: `docs/upstream/licence_flux2_klein_training.md`.
- Candidate round 1 used Krea 2 only.
- **Triggered 2026-12-24:** the Q05 body edits B1-B6 and C1-C6 were made with klein 9B. A master chosen from them carries this risk; original Q05 does not.

## Q-R2: Krea 2 Community License
- As recorded in F05 R2: free commercial use only below USD 1 M trailing annual revenue; a distributed derivative must carry "Krea" in its name.

## Q-R3: ComfyUI-Flux2Klein-Enhancer (CCC node), PolyForm Noncommercial
- Applies if Step 3 uses the CCC workflow unchanged.

**Controls while Q-R1 is open:** dataset, captions, any LoRA and every image derived from them stay private. No posting, no monetised use, no distribution.
