# 10-second continuity test, Stage A (2026-12-30)
Correction 2026-12-31: fault 1 below (hasty grip) came from the Blender movement, not from blended sections. See the final report.

Instance 68792158, limit USD 1.00. Low resolution only (480x848). No training. Stage B not started.

## Result
| Question | Result |
|---|---|
| 10 s in one uninterrupted shot | Yes: 300 frames at 30 FPS, two sections joined at 4.93 s |
| Join | One-frame wall step 0.6 of 255, movement change there 1.5 times the neighbourhood, not visible by eye |
| Light and background | Wall brightness 160.9 to 162.0 over the 10 s |
| Face | Same face by eye in front view and at 30 degrees, moles and jaw stay. Distance to the master with glasses on 0.47 to 0.53 from 4.5 s to the end, through the turn. That number is higher than without glasses (0.30 to 0.33) because the eyes are covered; use it for steadiness only |
| Sunglasses | Stay on, follow the turn, arm runs to the ear |
| Native 60 FPS | Possible, but stutters (below) |

## Native 60 against 30 interpolated to 60
Same Blender movement, same first picture, 4.93 to 6.2 s, which includes the fastest hand moment (5.2 s). Both without the glasses finishing.

| | Native 60 | 30 to 60 (RIFE 4.26) | Blender source |
|---|---|---|---|
| Hand speed, pixels per frame, mean / max | 9.6 / 22.6 | 9.6 / 11.4 | 8.9 / 10.1 |
| Unevenness between neighbouring frames | 1.00 | 0.05 | 0.01 |
| Speed curve against Blender (1 = identical) | 0.10 | 0.93 | |
| Hand sharpness (Laplacian variance) | 151 | 122 | (other texture) |
| Time | 168 s for 77 frames | 7 s on top of the 30 FPS clip | |

Native 60 repeats a pattern of four frames: nearly still, normal step, double step, normal step (order varies). Both native runs show it, from different first pictures. The movement file given to the model was checked and is even. The period equals the four-frame compression of the video model; that this is the cause is our explanation, not proven.
Decision: generate at 30 FPS, make 60 FPS with RIFE. The interpolated hands are slightly softer.

## All runs, including the failed ones
| Run | Time | Outcome |
|---|---|---|
| ten_preview1, 10 s in one run with six overlapping sections | 1064 s | Failed after 5.7 s: glasses vanished and came back in her hands. Seconds 0 to 4.93 used |
| ten_part2, from frame 112 | 674 s | Failed: she took the glasses off |
| ten_part2b, from frame 148, new text | 473 s | Used |
| 60 FPS test on the raise | partly | Stopped: not the fastest movement |
| fps30_lower, from 4.2 s | 116 s, plus two stopped starts | She took the glasses off, not used for the comparison |
| fps60_lower, from 4.2 s | 327 s | Glasses stayed on, stutter |
| fps60_free, from 4.93 s | 168 s | Used for the comparison |

## Faults left in the preview
1. 3.1 to 3.5 s: the grip changes from closed hand to open pinch too fast, and a dark tuft of hair appears beside the lens on the right of the picture. It lies where two of the overlapping sections blend. Stage B plan: seconds 0 to 4.97 in one run without overlapping sections, as in the finished 5-second video.
2. 9 to 10 s: a symmetrical closed-lip smile, not a one-sided smirk.
3. 7.0 to 8.5 s: window reflection in the lenses is streaky and a little strong.
4. Fingers are soft while moving fast (motion blur plus low resolution).

## What we learned
- Wan reads the start photo again in every section. An object that changes place needs one start photo per state (photo A in the hands, photo B on the face).
- Do not start a section while the hands still hold the glasses. Start it when they are free.
- Text for photo B must not describe her eyes. "Lenses completely hide her eyes" and "her hands are empty" are needed.

## Cost, backup
4,089 s from start to verified backup, USD 0.75 of 1.00. Private backup `qira_v2/video/wan_animate2_10s_stageA`: 2,185 files, every hash matches, repository private. Preview 3, the final 5-second video, Krea and V1 were not changed.

## Stage B estimate (not started)
Two sections at 720x1280 (149 and 153 frames) about 28 to 31 min each, second start photo and Blender layers about 10 min, a small test of the smirk about 8 min, finishing, RIFE, checks and backup about 15 min: 90 to 95 min, about USD 1.00 to 1.05. Proposed limit USD 1.25.
