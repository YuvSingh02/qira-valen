# GRWM Reel: full-body movement test (2026-12-31)
Approved scope: sway and turn only, winter outfit, no sunglasses, limit USD 0.40. No training. Stage A not continued.

| | Sway | Full turn |
|---|---|---|
| Length | 81 frames, 2.7 s | 113 frames, 3.8 s |
| Size | 576x1024, 30 FPS | same |
| Movement | written by hand, both feet planted | recorded human turn on the spot (CMU 69_17, free for research and commercial use), pauses tightened, Qira's own upright posture |
| Wan time | 309 s | 523 s |

## Results
| Check | Sway | Turn |
|---|---|---|
| Face distance to the V2 master (start photo 0.25; lower is closer) | 0.31 to 0.44 | 0.41 to 0.54 before turning away, 0.35 to 0.52 after; not measurable from 0.9 to 2.7 s |
| Planted soles | no measurable movement (match 0.98 or higher) | automatic check valid in only 4 of 9 planted phases (at most 1.1 cm), see below |
| Background light | 184.7 to 185.5 | 183.5 to 185.4 |
| Outfit | same jacket, trousers, boots, earmuffs throughout | same; the back was made up by the model from one front photo and is plausible |

Figures are from a second run of `w_check.py` on the two delivered files. The first version of this report had slightly different face and light figures and wrongly counted 6 of 9 boot phases as measured.

Boots in the turn: 2 phases measured the deck instead of the sole (dark share 0.11 and 0.12), 3 lost the sole (readings of 5.5, 7.7 and 8.9 cm, match 0.30 to 0.85). Those 3 phases, and the second deck phase, were checked by eye on enlarged frames: the edge of the planted sole stays on the same board within about 2 pixels of the video. The other deck phase (left boot, frames 3 to 38) was only looked at in part. `w_check.py` needs a better sole tracker before the boot numbers can be trusted in a turn.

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
