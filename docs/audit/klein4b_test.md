# Klein 4B compatibility and one masked edit on a copy of C5 (2026-12-25)
**Verdict: technically compatible, but this first result is NOT good enough for a V2 master.** One image generated, nothing retried. C5 and V1 untouched.

| Check | Result |
|---|---|
| Files | flux-2-klein-4b, qwen_3_4b, flux2-vae: 16.1 GB, sha256 verified, Apache 2.0 |
| Masked chain | Runs. Removed: consistency LoRA (9B only), IdentityGuidance (noncommercial pack) |
| CCC 4.01 copy | Loads in the editor with 4 pinned packs added; only complaint is Mick's own missing sample picture (LoadImage #535). Not queued, so CCC image quality on 4B is unproven |
| Run | 37.1 s, peak VRAM 14,545 MiB, 0 OOM, seed 2612701, 20 steps, guidance 4 |
| Face and hair | rows 0-589 difference 0; hair pixels lower down max difference 1/255 |

Added outline: bust 15, waist 5, hip 16 px per side. By eye the model drew the body back to roughly C5's own width, so the result is not clearly fuller than C5.
Flaws: scratch-like marks on belly and thighs, pale band where the tank neckline was, dull midriff colour versus the arms, ghost edges beside the hips, blurred patch on the inner left arm.
Suspected, untested: 20 steps suits the 9B recipe, while ComfyUI documents 4 steps for the distilled 4B; the mask starts at the old neckline.
Environment: KJNodes, Easy-Use, Impact-Pack, was-node-suite were added to the shared ComfyUI; no existing Python package version changed. The V1 recipe has not been re-run since.
Licence: C5 contains Klein 9B pixels; a clean V2 master should start from the Krea-only twin.
Images: private HF `v2/feasibility_klein4b` (10 files verified).
