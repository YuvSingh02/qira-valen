# GRWM Reel: full-body movement test (2026-12-31)
Approved scope: sway and turn only, winter outfit, no sunglasses, limit USD 0.40. No training. Stage A not continued.

| | Sway | Full turn |
|---|---|---|
| Length | 81 frames, 2.7 s | 113 frames, 3.8 s |
| Size | 576x1024, 30 FPS | same |
| Movement | written by hand, both feet planted | recorded human turn on the spot (CMU 69_17, free for research and commercial use), pauses tightened, Qira's own upright posture |
| Wan time | 310 s | 527 s |

## Results
| Check | Sway | Turn |
|---|---|---|
| Face distance to the V2 master (start photo 0.25; lower is closer) | 0.32 to 0.40, one blink 0.48 | 0.41 to 0.55 while turning away, 0.34 to 0.52 after the turn |
| Planted soles | no measurable movement (match 0.98 or higher) | 6 of 9 planted phases at most 1.3 cm; in 3 phases one boot covers the other and the measurement is not valid, by eye no sliding |
| Background light | 185.8 to 186.8 | 184.8 to 186.6 |
| Outfit | same jacket, trousers, boots, earmuffs throughout | same; the back was made up by the model from one front photo and is plausible |

## Faults
1. Earmuff band: slim from the front and back, but a wide headband from the side (about 0.7 to 1.2 s and 2.2 to 2.9 s).
2. After the turn her face is a little rounder and the smile wider than before it.
3. The sway is calmer than in Blender: the model kept the narrow stance of the start photo, so the free heel does not lift.
4. The puffer keeps its shape well but hardly bounces.

## What we learned
- A block model of the set and outfit as image-to-image input gave six usable full-body photos out of six.
- `face_place.py` puts the approved face on a small full-body face: distance 0.41 before, 0.25 after.
- Stance and feet follow the start photo. For another stance the start photo needs it.
- One front photo is enough for a full turn, except for details that look different from the side.

## Time and cost
1,187 s from the first GPU load to the stop: USD 0.22 of 0.40. One minute was lost to a wrong Python for the photo step. The machine also waited unused while the character and the movement were built; that idle time is billed too and is not in this figure.

Files: `prepare.sh` (processor only), `gpu1.sh` (photos and movement clips), `gpu2.sh` (both previews), `w_check.py`, `backup_test.py`.
