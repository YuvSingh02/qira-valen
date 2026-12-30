# Final sunglasses video (2026-12-30)

720x1280, 30 fps, 150 frames, 5.000 s, H.264. Seed 830101. No training. Preview 3 is untouched and stays the fallback.
How to repeat all of it: `WORKFLOW.md`. Settings: `final.json`. One generation, no second attempt.

## What changed after Preview 3
- **Eyebrow:** both brows and outer eye corners come from the approved messy-bun picture of the same face, where no hair covers them (`start_photo2.py --v4`).
- **30 fps without interpolation:** the Blender clip was rendered at 720x1280 and 30 fps, and Wan generated every frame.
- **Finishing:** same Blender arms and lens finish as Preview 3. The outlines were carried over automatically (`keys_transfer.py`, fit 0.88 to 0.95) and checked by eye.

## Checks (`final_check.py`)
| Check | Final | Preview 3 |
|---|---|---|
| Face distance to V2 master, mean before the glasses (lower is closer, noise about 0.05) | 0.34 | 0.35 |
| Same, eyes open (1.35 to 1.8 s) | 0.28 to 0.34 | 0.28 to 0.35 |
| Shimmer on the still wall | 0.094 | 0.095 |
| Largest one-frame brightness step, whole picture (0 to 255) | 0.51 | 0.55 |
| Largest one-frame brightness step, wall | 0.72 | 0.46 |
| Repeated frames | 0 | 0 |
| Sharpness of even against odd frames | 0.99 | 0.99 |
| Movement against Blender | 0.998, 2 frames later (0.07 s) | 0.986, 2 frames later (0.08 s) |

Fingers: both hands looked at every 5 frames up to frame 135, and the last 20 frames every 4. No extra, missing or merged fingers seen.

## Known small faults
- The wall gets about 1 percent brighter for a moment in frames 5 to 9 (first 0.3 s). The whole picture gets about 5 percent brighter over the clip, as in all previews.
- One small pale mark in the bangs above the brow on the left, visible at about 1.6 s when enlarged. It comes from the join in the start photo.
- Lips slightly fuller than in the master, as in the previews.
- The ends of the glasses arms behind the ears are hidden by hair in this view.

## Time and cost
Wan: 31.5 min for 153 frames at 720x1280 (167 s per step, 10 steps, 5.2 min of setup in the first), peak GPU memory 40.3 GB, pose cache in system memory. Finishing, checks and backup: 1.8 min.
In total about 39 min, about USD 0.43 (limit 0.50).

## Private backup
`qira_v2/video/wan_animate2_final`: 307 input files and 383 result files (raw frames, finished frames, video, checks, scripts, Blender file, arm layer, start photo). All hashes match, repository private.
