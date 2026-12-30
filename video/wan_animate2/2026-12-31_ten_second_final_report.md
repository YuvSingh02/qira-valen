# 10-second video, final (Stage B, 2026-12-31)
720x1280, one uninterrupted shot. Native 30 FPS (300 pictures) and 60 FPS interpolated with RIFE 4.26 (600 pictures; the last one is repeated once to reach 10.0 s). Instance 68792158, limit USD 1.25. No training.

## Gate before the full-size run
| Test (480x848) | Result |
|---|---|
| Grip at 3.1 to 3.5 s | Passed. Strongest unexplained change 1.61 (Stage A: 2.95). The hand opens and grips again over 21 frames instead of 13, seen frame by frame |
| One-sided smirk | Passed, used. One mouth corner lifts, slight cheek crease on that side |

Correction to the Stage A report: the hasty grip was not caused by blended sections. It was in the Blender movement. It was fixed there. A first grip test with the old movement was stopped after less than a minute because it would have repeated the fault.

## Checks of the finished video
| Check | Value |
|---|---|
| Wall brightness over 10 s | 158.1 to 158.5 of 255 |
| Join at 4.93 s | wall step 0.32, change 1.8 times the neighbourhood, not visible by eye |
| Face distance to the V2 master before the glasses | 0.27 looking at the camera, 0.34 to 0.38 looking down (lower is closer, noise about 0.05) |
| Face with glasses, 4.75 s to the end | 0.49 to 0.55, through the turn (steadiness only: the eyes are covered) |
| Glasses outline, shake | median 0.2 px, as in the approved 5-second video |
| Contact in Blender (every second frame, 2.9 to 4.6 s) | glasses in head at most 0.9 mm, hand in glasses at most 2.4 mm, hand in face 0 |
| 60 FPS | originals unchanged (at most 2 of 255), new pictures 8 percent softer on average, weakest places (hands at 5.2 s) looked at: no double fingers |

## Remaining small points
- A loose strand of her hair beside the lens (picture right) comes into view at about 3.5 s when the hand moves away. It is in the reference photo too.
- Fingers have motion blur at 5.0 to 5.4 s. In 60 FPS the pictures in between are slightly softer.
- Low-resolution identity numbers do not judge the turned face; that was judged by eye.

## Runs
| Run | Time | Used |
|---|---|---|
| grip test, old movement | stopped after under a minute | no |
| b_grip480 | 492 s (shared the GPU with Blender) | gate |
| b_smirk480 | 130 s | gate |
| b_part1_720 | 1,810 s | yes |
| b_part2_720 | 1,895 s | yes |
| Glasses outline taken from the low-resolution clip | failed: strip of reflection visible, frame 104 broke | replaced by marks at full size |

Reusable steps and everything that failed: `WORKFLOW.md`.

## Cost and backup
5,613 s from the start to both videos delivered and the backup verified: USD 1.03 of 1.25. Private backup `qira_v2/video/wan_animate2_10s_final`: 1,907 files, every hash matches, repository private. Preview 3, the final 5-second video, Krea, V1 and all approved masters were not changed.
