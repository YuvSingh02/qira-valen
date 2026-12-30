# WAN 2.2 image-to-video: plan for three tests

Status, 2026-12-30: **approved and run. Results: `2026-12-30_i2v_test1_report.md`.** The plan below is kept as written before the run.

## Mick's workflow
Mick's WAN 2.2 file (`260713_MICKMUMPITZ_WAN-2-2-VID_1-0.json`) is text-to-video. He has no image-to-video workflow in our files. The proposal is his settings moved to the image-to-video models. This was already run on 8 clips in the earlier F05 project, on the same GPU type.

| | Mick-style (recommended) | Official template |
|---|---|---|
| Steps | 8, res_2s/beta57, split at 3, CFG 1, NAG 11/0.25/2.5 on the low-noise model | 20, euler/simple, split at 10, CFG 3.5, shift 5 |
| Extra LoRAs | lightx2v I2V (speed) 0.6; Instareal (realistic skin) 0.7/0.6 | none |
| Character LoRA | none | none |
| F05 result, 720x1280, 81 frames | 16.7 min per clip, 45.9 GB peak, better freckles and pores, calmer motion | 33.1 min (first clip, with loading), 47.2 GB peak, identity held, smoother skin, too much motion |

Differences from Mick: image-to-video models and speed LoRA instead of text-to-video ones; full 16-bit models instead of 8-bit; his character LoRA, Lenovo and Stock Photography LoRAs left out; no added film grain, because it would hide real changes in skin detail.

## Tests (`tests.json`)
All 832x1040 (the photos' own 4:5 shape, no crop or stretch), 81 frames at 16 fps, one fixed seed each, one attempt each. The first 3 frames are trimmed (a brightness jump was seen in F05), leaving 4.9 s.

| Test | Start photo | Why |
|---|---|---|
| Head turn | Post 01 / 01 cover | Large face (269 px), visible freckles, facing the camera |
| Walking | Post 02 / 02 New York crosswalk | Full body, mid-step, facing the camera; the Post 01 walking face is smaller (69 px against 91 px) |
| Natural movement | Post 03 / 08 armchair | Closest to the V2 master of the 12 candidates measured (0.354) |

Measured afterwards: distance to the start photo and to the V2 master over time, skin detail inside the face, brightness, visible motion; then a frame-by-frame look at eyes, hands and feet. Failures are reported, not regenerated.

## Compatibility
- `check.py` had ComfyUI validate all three tests in both setups: every node is present and the start photos load. The only things missing are the model files. It refuses to submit if the models exist, so it cannot generate.
- Node packs are at the versions used in F05, in `/workspace/wan_i2v`, on their own port (8401). The Krea environment's package list is identical before and after.
- Text encoder and VAE are already on the machine.
- Memory: 45.9 GB of 48 GB measured in F05 at a slightly larger size. Tight, but it ran.
- Disk: 44 GB free, 58.8 GB needed. The 54 GB WAN **text-to-video** base-model cache from Pilot 02 has to be deleted first (public, downloadable again). Without deleting, the 8-bit models (30.2 GB) fit, but their skin quality has not been tested here.

## Cost at $0.662/h (estimate)
| Step | Time |
|---|---|
| Download and check models | 10-20 min |
| Three clips | 50-55 min |
| Measuring, review, private backup, report | 20-30 min |
| **Total** | **80-105 min, about $0.90-1.20** (proposed limit $1.50) |

Adding the official setup for comparison: up to about 100 more minutes, about $1.10.

## Limits to expect
- Without a character LoRA, WAN knows her only from one photo. Whatever the photo does not show, such as the far side of the face in the head turn, is guessed.
- The walking face is small, so it is the weakest test for likeness.
- The speed LoRA can cause slightly slow motion.
