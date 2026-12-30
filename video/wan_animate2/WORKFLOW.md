# Reusable workflow: Blender movement -> Qira video (Wan Animate 2)

Order of tools: **approved master photo** (who she is) -> **Krea + V2 LoRA** (start photo) -> **Blender** (movement and object layers) -> **Wan Animate 2** (applies the movement) -> **finishing** (arms and lenses from Blender) -> **checks** -> **private backup**.
No training in any step. Pictures, clips and weights go only to the private Hugging Face repository, never to GitHub.

All paths are on the GPU machine. `V=/workspace/qira-valen/video/wan_animate2`, `P=/workspace/facev/bin/python` (OpenCV, dlib).

## 0. Once per machine
| Step | Command | Result |
|---|---|---|
| Wan Animate 2 | `bash $V/setup.sh` | own ComfyUI v0.50.0, own environment, 18 GB of models with checksums. Krea stays untouched. |
| Blender 5.3.1 | `bash /workspace/qira-valen/video/blender_sunglasses/run.sh` | scene built from scripts, first render |

## 1. Movement in Blender
1. Change the movement in `video/blender_sunglasses/f_anim.py` (key poses, glasses path, hinges), then `cd /workspace/sg && ./venv/bin/python f_anim.py`.
2. Check contact and clipping: `check.py`. Look through the camera: an object in front of the face appears higher than it is, so aim at the eyes as the camera sees them.
3. Render at the final size and frame rate: `render.py 40 1-150 720x1280 frames_v4` (about 1.9 s per frame), then make the MP4 (`-framerate 30`, bt709).
4. Object parts that Wan gets wrong (thin arms) as a transparent layer: `layer.py f.blend OUT 2.5 0 149 100 720x1280 30`. 2.5 is the delay of Wan behind Blender in frames. The head and the front of the glasses hide what is behind them.
5. Give the Blender face closed lips with a slight smile. Wan pulls the face a little towards the Blender face.

## 2. Start photo
1. `start_photo.py` : Krea image-to-image from Blender frame 1, unchanged Krea settings, V2 LoRA 0.8. Pick by hands and pose.
2. `start_photo2.py --v4` : places the approved master face (moved, turned, evenly scaled only), brows from the approved messy-bun picture, the photo's own bangs on top, clean fabric, dark lenses. Coordinates in this script belong to photo `r2_e` and must be set anew for another photo.
3. `identity.py OUT.jpg NAME=FILE ...` : distance to the master and facial proportions. Aim for 0.25 or lower.

Rules learned:
- Do not repaint the face with Krea afterwards. Every pass moved it away from the master (0.20 to 0.37 or more).
- Leave out thin parts that must move on their own. Wan copies them from the photo without moving them.

## 3. Wan Animate 2
1. `bash $V/server.sh` (port 8402).
2. Settings file, see `final.json`: `size`, `length` (4n+1, at least the number of frames), `frames`, `fps`, `cache_device` (`gpu` for previews, `cpu` for full size), `limit_usd`, `clock` (file with the start time).
3. `run.py final.json`. It refuses to start, and stops, at the cost limit.
4. Always make a 480x848 preview first (`preview3.json`, 24 fps, 121 frames, about 5.5 min).
   Full size 720x1280 with 153 frames takes about 31.5 min (about USD 0.35). Start `after_final.sh` as soon as Wan is running: it does steps 4 to 6 by itself.
5. 30 fps: render the Blender clip at 30 fps and generate every frame. No interpolation is needed.
6. Wait for `RUN_DONE` in the log before stopping the server.

## 4. Finishing
1. First clip of a movement: mark the front, hinges and lenses in 4 to 5 frames. `mark_view.py` shows a grid, points go into `glasses_keys.json`.
2. Later clips of the same movement, any size and frame rate: `keys_transfer.py OLD_FRAMES OLD_TRACK.json NEW_FRAMES 150 keys.json`.
3. `finish.py FRAMES OUT keys.json LAYER_DIR` : follows the glasses, adds the arms behind hands and front, replaces the lens surface with a smooth dark lens and one soft highlight. All other pixels stay as generated.

## 5. Checks
`final_check.py` : distance to the master over time, flicker on the still wall and the whole picture, repeated or soft frames, speed against Blender, sheets of both hands and of the face. Look at the sheets, numbers alone miss finger errors.

## 6. Backup and documents
`backup.py` (tests) and `backup_final.py pre|post` (final) : private repository only, compares the hash of every file. Then add the report, a line in `docs/cost-tracking.md` and a status line in `docs/RESUME.md`.

## New movement or object: what changes
- Only another place or outfit: new start photo (2), the rest stays.
- Another movement of the same glasses: 1, then 3 to 6.
- Another object: model and layer in Blender, new marks in 4, or no finishing at all if Wan keeps the object correct.
- Movement from a real video instead of Blender: use that clip as `driver` at its own frame rate. There is then no Blender layer.

## Longer clips: 10 seconds, turning head, 30 and 60 FPS (Stage A and B, 2026-12-30/31)
Order for a 10-second shot. Everything below was used for the delivered video.

| Step | What | Command |
|---|---|---|
| 1 | Movement in Blender, one timeline for the whole shot | `g_anim.py IN.blend OUT.blend` (`SMIRK=one` gives the one-sided smirk) |
| 2 | Contact check: hands in glasses, glasses in head, hands in face | `check.py` |
| 3 | Small render of the movement, then the low-resolution gate | `stageB_tests.sh` |
| 4 | Look at the critical seconds frame by frame. Only go on if they pass | sheets by eye, plus the change measure in the report |
| 5 | Full-size run: movement, section 1, second start photo, section 2, join, finishing | `stageB_full.sh smirk` |
| 6 | Look at the outline sheet and the finished pictures, mark more frames where needed | `outline_sheet.py`, `mark720.py` |
| 7 | 60 FPS, both videos, checks | `stageB_deliver.sh` |
| 8 | Private backup, every hash compared | `backup_stage_b.py` |

Rules for sections
- One section per state of an object, and one start photo per state. Here: photo A with the glasses in her hands (0 to 4.93 s), photo B with the glasses on and arms down (4.93 to 10 s).
- Photo B: `photo_b.py` (low resolution) and `photo_b720.py` (full size: torso and head from finished 720x1280 pictures, only the relaxed arms from the low-resolution one).
- Section 2 starts from the last picture of section 1: `continue` in the settings with that picture and its index. `join.py` puts them together and evens out the light.
- Cut where the hands touch nothing. A section that starts with the hands on the glasses makes her take them off.
- No overlapping sections (`windows`): they read the start photo again and the glasses jump back into her hands.
- Text for photo B: never describe her eyes. Say that the lenses hide the eyes, that the glasses stay on and that her hands are empty.

Rules for the movement
- A fault that shows up in Wan is often already in the Blender movement. Look at the Blender frames of the same moment first. The hasty change of grip (Stage A, 3.1 to 3.5 s) came from there: 13 frames were too few, 21 look natural.
- Fingers that change from one grip to another need about 0.7 s.
- Test an expression on its own short clip (61 frames, about 2 min) before the full-size run.

Finishing
- Full size: `glasses_720.json` holds one fully marked frame (master) and 16 landmarks in other frames. `mark720.py` shows a large, brightened view with a pixel grid, `keys_master.py` makes the key frames, `finish10.py` follows the glasses on their rim (`rim`), held to the Blender movement. Mark every 6 to 8 frames while she raises the glasses, every 25 to 40 while they sit, and every step of about 8 degrees in the turn.
- Always look at `outline_sheet.py` (outline beside the result) before going on. Matching scores alone missed a bad frame.
- `keys_same.py` (outline taken over from an earlier clip) is good enough for the low-resolution test only.
- The Blender arms are only needed while the glasses are carried (0 to 2.1 s). After that Wan draws them correctly, so `layer10.py ... arms 66` renders 66 pictures, not 300.

60 FPS
- Generate at 30, then RIFE 4.26. The original pictures stay unchanged at the even positions.
- Native 60 is possible but stutters with this model: every fourth picture stands nearly still, the next one jumps double.

## Failed approaches (do not repeat)
| Tried | What happened | Instead |
|---|---|---|
| Repainting the face with Krea after placing the master face | The face moved away from the master in every pass | Place the approved face, only move, turn and scale it |
| Thin glasses arms generated by Wan while she carries them | Arms bent, doubled or stood still | Blender layer for these frames |
| 10 s in one run with six overlapping sections | Glasses vanished at 5.7 s and came back in her hands | Two sections, two start photos |
| Section 2 from the moment her hands still hold the glasses | She took them off (twice) | Start when the hands are free |
| Text that mentions green eyes in section 2 | Model removed the glasses to show the eyes | Text without eyes |
| Native 60 FPS | Stutter in a pattern of four pictures, two runs | 30 FPS plus RIFE |
| Frame rate test on a slow movement | Said nothing about fast hands, stopped | Test the fastest moment |
| Taking the glasses outline from the low-resolution clip to 720x1280 | The strong window reflection in the full-size lenses misled the fit, one frame ran away completely | Mark at full size, match on the rim only, hold it to the Blender movement |
| Blaming the blended sections for the hasty grip | Wrong: it was in the Blender movement | Check the driver frames first |
| Stopping the server while a run was still working | One preview lost at 70 percent | Wait for `RUN_DONE` |
| Pasting `ffmpeg` with more commands behind it into the terminal | ffmpeg reads them as its own input | `</dev/null` or a script file |
