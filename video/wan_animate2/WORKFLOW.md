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

## Longer than 5 seconds, turning head, 60 FPS (Stage A, 2026-12-30)
- One section per state of the object, one start photo per state (`photo_b.py` makes the second one). No overlapping sections (`windows`): they re-read the start photo and the object jumps.
- Next section: `continue` in the config, with the last good picture and its index. Join with `join.py` (evens out the small brightness step). Choose the join when the hands are free.
- Finishing with a turning head: `finish10.py`, `track.py`, keys from `glasses_keys.json` + `glasses_keys_turn.json`. Check with `check10.py`.
- 60 FPS: generate at 30, then `rife.py` (keeps the original pictures at the even positions). Native 60 stutters with this model, see the Stage A report.
