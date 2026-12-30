# Wan Animate 2, test 3: bangs, sunglasses arms, lenses (2026-12-30)

One finished preview (480x848, 120 frames, 5.000 s, seed 830101, same settings). No training. No final render.
A first run of this preview was lost: Claude stopped the server at about 70 percent by mistake (about USD 0.04).

## Changes
- `start_photo2.py --v3`: approved master face only up to the brows, the photo's own bangs stay on top. No arms drawn, one soft reflection in the lenses.
- Blender: more tilt and arms slightly open, so they pass over the ears (one short touch of 1.9 mm, before 4.6 mm).
- Preview 2 showed that Wan copies the arms from the still photo. So Wan now makes the clip without arms, and `finish.py` adds them from Blender (`blender_sunglasses/layer.py`): they follow the hinges, her hands and the front of the glasses hide them. From 2.4 to 2.7 s the layer fades out, because her hands and then her hair cover the arms.
- Wan again invented rough reflections. `finish.py` replaces the lens surface in every frame with a smooth dark lens and one soft highlight. It follows the frame from five hand-marked frames (4, 44, 60, 74, 85).

## Checks
| Check | Finding |
|---|---|
| Face, eyes open (1.4 to 1.8 s) | 0.28 to 0.29, preview 2 was 0.25 to 0.26. Noise about 0.05. |
| Face, mean of 12 frames before the glasses go on | 0.34 in both |
| Skin and bangs | Tufts gone, own bangs, freckles on the forehead back |
| Arms | Short, behind the frame while held, hidden by hands and hair when worn, no hanging arms |
| Lenses | Smooth in all sheets checked, no texture |
| Fingers | No extra, missing or merged fingers seen in the frames checked |

## Limits
- The brow on the right of the picture has a small dark peak and a greyish outer end, left over from joining the face to the bangs. To repair in the still photo before the final render.
- The face comparison sheet shows frames before the lens finish, so the rough reflection is still visible in its last picture.
- The ends of the arms behind the ears are hidden by her hair in this front view, so they cannot be seen there.
- Arms and lenses are placed after generation. The marked points must be scaled for the final size, and checked again there.

Cost: 15:48 to 16:04 UTC, about USD 0.17 (limit 0.20). Waiting time of the GPU before 15:48 is not included.
