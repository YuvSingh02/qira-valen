# Motion reference: putting on sunglasses (Blender -> Wan Animate 2 -> edit)

Status, 2026-12-30: **Blender test finished. No WAN generation yet, waiting for approval of the preview and the cost.**

## What it is
A 3D stand-in performs the movement. It is not Qira and will not be in the Reel. The real picture comes from Krea with the V2 LoRA; Wan Animate 2 moves that picture like the stand-in.

- 1080x1920, 30 fps, 150 frames, static camera, waist up, soft window light
- Blender 5.3.1, Cycles. Character: MakeHuman/MPFB base (CC0 assets), 163-bone rig plus arm controls, face shapes for blink, smile and brows
- `run.sh` rebuilds the .blend from the scripts and renders it

| Time | Frames | Action |
|---|---|---|
| 0-1 s | 1-30 | holds the open sunglasses at chest level, looks at them, one blink |
| 1-2.5 s | 31-75 | raises them in an arc, looks up to the camera |
| 2.5-3.5 s | 76-105 | arms tilt over the ears, slide on, blink |
| 3.5-4.5 s | 106-135 | changes grip, thumb and index nudge the frame twice |
| 4.5-5 s | 136-150 | hands down, chin up, slight smile |

## How the contact works
`solve.py` computes wrist and finger angles so that the skin of thumb, index and middle finger rests on chosen points of the frame. The hands follow the glasses, so they cannot slip. Checked on every frame before the last tilt, sleeve and lowering changes, and again on frames 60-121 after them (`check.py`):
- finger pads to the frame: at most 0.3 mm while holding, 0.6 mm while adjusting
- fingers press at most 2.0 mm into the frame (skin does not flatten in this model)
- glasses in the head: at most 1.9 mm, nose pads, frames 97-100
- hands in the face: none
- the change of grip (frames 105-117) and the lowering are free movement without contact

## Known limits
- The skin does not flatten and the top has no cloth simulation.
- The hands come down quickly: about 1.5 m/s at the peak, because the brief gives this only half a second.

## Wan Animate 2: compatibility
Sources: model card Wan-AI/Wan2.2-Animate-2-14B, docs.comfy.org tutorial, Comfy-Org/Wan-Animate-2.
- Released 2026-08-07, Apache 2.0. Reads the motion video directly, no skeleton step. A rendered person is therefore usable in principle; no official statement about 3D characters was found.
- Works at 24 fps in blocks of 81 frames. Our 5 s become 120 frames and need two blocks with a join at about 3.4 s, in the middle of the adjusting. The 30 fps master stays; a 24 fps copy is made for WAN.
- Look comes from the picture and the prompt, background from the prompt. **The sunglasses must be in the Qira picture.** Best: a new Krea picture in the pose of frame 1, 9:16, holding the same black sunglasses.
- Not documented: objects held in the hand and hands in front of the face. That is the main risk of this test.
- Needs ComfyUI 0.36.0 or newer for the built-in loop; ours is 0.28.2. It would be installed separately, Krea stays as it is.

## Cost estimate at $0.662/h, existing GPU
Not measured for this model on this GPU. Scaled from our own WAN image-to-video run (about 50 s per model pass at 832x1040, 81 frames).

| Step | Time | Cost |
|---|---|---|
| Separate ComfyUI, models (about 18 GB), checks | 20-30 min | $0.22-0.33 |
| Krea start picture, a few candidates | 5-10 min | $0.06-0.11 |
| Small test, 480x832, fast model, 5 s | 8-15 min | $0.09-0.17 |
| Final, 720x1280, fast model, 5 s | 20-35 min | $0.22-0.39 |
| Review, private backup, report | 15-20 min | $0.17-0.22 |
| **Total** | **70-110 min** | **about $0.75-1.20** |

The full-quality model (40 steps) instead of the fast one (10 steps) would take roughly 2-4.5 h for the 5 s, about $1.50-3.00.
