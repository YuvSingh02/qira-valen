# Wan Animate 2, test 1: Blender sunglasses movement on Qira (2026-12-30)

One low-resolution preview, one attempt. No training. No final render yet.

**Result:** the movement transfers well and it is the best of the Wan video tests so far by eye. Not ready for a final render: the start photo needs repair first.

## Setup
- Model: Wan Animate 2 distilled (int8), official ComfyUI template settings: 10 steps, simple, shift 5, lcm, cfg 1, pose cache on GPU (int8). Seed 830101. Settings: `preview1.json`.
- Own ComfyUI (v0.50.0) in `/workspace/wa2`. Krea and the earlier WAN setup were only read; the start photo step added `wa2_*` pictures to Krea's input and output folders.
- Movement: Blender clip, 24 fps, 120 frames. 121 frames made in one pass, extra last frame dropped: 120 frames, 5.000 s, original speed.
- 480x848. 325 s generation, peak GPU memory 45.7 of 48 GB.

## Start photo (Krea V2 LoRA, unchanged settings)
- Round 1 (6 photos) and round 2 (6 photos): good face and hands, but the arms of the glasses pointed up in all 12.
- Chosen: `r2_e`. Krea repaints of the two arms at 0.45/0.6 (tried twice) grew stubs back; at 0.2/0.3 they left traces. Final photo uses copied fabric over the arms, no repaint.
- Face distance to the V2 master 0.42 (lower is closer, noise about 0.05).

## Checks
| Check | Finding |
|---|---|
| Face | 0.45 mean before the glasses go on (0.38 to 0.48 up to frame 45), start photo 0.42. Steady, freckles stay. 0.55 with glasses on, but the eyes are covered then, so that number is not a fair likeness score. |
| Fingers | No extra, missing or merged fingers seen in the frames checked (about every third frame, plus close-ups). Slight blur when the hands drop. |
| Sunglasses | One pair, same front shape throughout. Arms are never visible, so they look like a front without arms when held up. Lenses change from see-through to nearly black. A small grid-like square sits in one lens. |
| Motion | Follows Blender closely (movement curves correlate 0.92, about 2 frames late, 0.08 s). No jumps or flicker found. |
| Deviation | Frames 60 to 78: glasses rest on the forehead above the eyes, higher than in Blender, then slide down. |
| Brightness | Rises about 5 percent over the clip. |
| Top | Faint patches near the neckline, from my repair of the start photo. |

## Next, if approved
1. Repair the start photo: glasses with arms pointing back, clean fabric, clean lens.
2. Lower the glasses in the Blender clip between 2.5 and 3.3 s.
3. One more low-resolution preview, then the final 720x1280 clip. Estimate USD 0.40 to 0.60 together. The final clip is an estimate only; it was not timed. The pose cache must move to system memory at that size.

Cost of this test: 14:49 to about 15:15 UTC, about USD 0.29 (limit 1.00).
