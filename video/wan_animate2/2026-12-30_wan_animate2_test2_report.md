# Wan Animate 2, test 2: face drift, sunglasses, Blender movement (2026-12-30)

One preview (480x848, 120 frames, 5.000 s, seed 830101, same settings as test 1). No training. No final render.

## Where the face drifts
Distance to the approved V2 master (dlib, lower is closer, noise about 0.05). Proportions against the mean of the five approved masters, eye-to-eye distance = 1.

| | Distance | Mouth width | Nose length | Jaw width | Lip height |
|---|---|---|---|---|---|
| Start photo 1 (Krea) | 0.42 | -10% | +4% | -4% | +14% |
| Preview 1, 1.4 to 1.8 s | 0.41 to 0.43 | -10 to -11% | -2 to +4% | -4 to -6% | +12 to +22% |
| Start photo 2 | 0.24 | +1% | +2% | +1% | +6% |
| Preview 2, 1.4 to 1.8 s | 0.24 to 0.26 | -5 to -7% | -1 to -6% | 0 to -5% | +8 to +19% |

- The main drift starts in the Krea start photo. Part of the mouth difference is expression: the masters smile slightly.
- Wan adds a smaller drift (fuller lips, narrower mouth), in the direction of the Blender face. It is reduced, not gone.
- Repainting the corrected face with Krea V2 LoRA made it worse at every strength tried (0.2/0.3/0.4/0.5: 0.37/0.42/0.47/0.41 against 0.20 unpainted), so no repaint is used.

## Changes
- `start_photo2.py`: face of the approved V2 master placed by moving, turning and even scaling only; colour matched to the light of the photo. Old upright arms filled with fabric of the same photo, new arms drawn as in Blender, plain dark lenses.
- Blender: glasses peaked 29 px above the eyes in the camera view (480x848), now at most 5 px. Lenses opaque, lips closed with a slight smile. Rendered at 540x960, 48 samples for this preview.

## Result
| Check | Finding |
|---|---|
| Face | Better: 0.42 to about 0.25 in open-eyed frames (1.4 to 1.8 s); 0.45 to 0.37 on average before the glasses go on, which includes the frames where she looks down |
| Glasses on forehead | Fixed |
| Faint patches on the top | Fixed |
| Arms of the glasses | Half fixed. Visible while held. From about 2.2 to 3.9 s they hang down beside her cheeks instead of running back to her ears. Copied by Wan from the start photo; in Blender they are hidden behind her head. |
| Lenses | Not fixed. No square mark, but the lens on the left of the picture shows a rough reflection for most of the clip. The Blender lenses are clean. |
| Bangs | New fault: two dark tufts above the brows, one smudged. They came with the pasted face. |
| Freckles | Fainter than in preview 1, closer to the master, partly lost at this size. |
| Fingers | No extra, missing or merged fingers seen in the frames checked. |
| Blender | Arms cut up to 4.6 mm into the ears for a few frames (91 to 94). Not visible from the front. |

## Next, if approved
1. Paste the face only below the brows, keep the photo's own bangs.
2. Start photo with arms pointing straight back, only the hinge ends visible.
3. Cover the lenses in the finished frames with a plain dark tint that follows the frame, since Wan invents the reflection.
4. One more preview (about USD 0.15), then the final clip.

Cost: 15:24 to 15:42 UTC, about USD 0.20 (limit 0.25).
