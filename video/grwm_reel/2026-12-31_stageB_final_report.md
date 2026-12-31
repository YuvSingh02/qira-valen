# GRWM Reel, Stage B: final Reel at 720x1280 (2026-12-31)
Delivered: `Qira_GRWM_Reel_720x1280_30fps.mp4` (874 pictures, generated at 30 FPS) and `Qira_GRWM_Reel_720x1280_60fps.mp4` (1,748 pictures, RIFE 4.26 shot by shot, never across a cut). 29.13 s, 23 shots, no sound. No training, nothing published.

## Reported issues
| Issue | Fix | Result |
|---|---|---|
| Trousers became leggings (14, 17, 18, 20) | Trousers of two approved photos (full: shot 9, close: shot 8) used as real pixels in the start photos of 10 shots; text names belt loops, fly, pockets | Same tailored trousers in every shot |
| Boots differed (11, 12, turn) | Master boots the same way; one photo for both halves of the turn | Same padded boots with black sole. In the turn the shaft is a little plainer |
| Snow stayed in her hands (20) | Drawn burst of snow, cut before the heap is seen again | Done. The heap itself does not get smaller |
| No falling snow | One continuous light flurry over the whole Reel | Done |
| Standing still at the end of shots | New movement tables, always a little sway, shorter cuts | No frozen endings; the quietest are shots 7 and 22 |
| Sleeve notch (14), hands at the edge (12, 21) | New photo, closer arm poses | Gone |
| Weak faces (12, turn) | Approved face on front photos, higher resolution, front photo for the turn | Shot 12: 0.36 to 0.40 (was 0.42 to 0.56). Turn: 0.44 to 0.56 before, 0.38 to 0.39 at the end |
| Opening | Starts in the middle of a hop on the cold boards, then a shivering close-up with visible breath | New |

## Face distance to the V2 master (lower is closer, 0.05 is noise)
Close with visible eyes: 0.26 to 0.44. Full body with visible eyes, facing the camera: 0.29 to 0.54, mostly 0.31 to 0.42. With sunglasses: 0.42 to 0.65, not comparable because the eyes are covered. Brightness of the background: within about 1 level in every shot (shot 21 not measurable, her arm crosses the measuring field).

## Still visible to a careful eye
- Shot 10: the held jacket looks a little smaller than the worn one.
- Knit hem shows under the jacket when she lifts her arms (14, 20, 21).
- The turn before she faces away is the weakest face.

## Failed attempts
- First version of the opening: blotchy skin on the shins, from the start photo. Leg repaired in the photo, shot made again.
- Turn photos with diamond-quilted boots, sunglasses photo with a ragged sleeve: photos made again before any video.
- Shots 13, 14, 18, 20: a step in the hip line where master trousers and painted part meet. An automatic warp made it worse and was dropped; a light Krea touch-up of the hip band worked (`hipband.py`), four shots made again.
- First private backup stopped: disk full, because files were copied first. Now links are used.
- The second backup run reported about 1,000 files as bad. False alarm: `repo_info` returns a shortened list for large repositories. `verify_b.py` reads the full listing: 3,473 of 3,473 files present, every hash equal, repository private.

28 video runs, 23 used.

## Method, new parts
`shotsB.py` (movements), `refsB.py` (master trousers and boots), `matteB.py`, `hipband.py`, `legfix.py`, `wanqB.py` + `selectB.json` (queue with cost stop), `finB.py` (sky repair, RIFE per shot, snow, breath, blown snow), `checkB.py`, `backup_b.py`.
Rule learned: clothes that must stay the same have to be the same pixels in the start photos. Words alone are not enough.

## Cost
23:17 to 02:36 UTC, 199 min including idle time and retries, at USD 0.662/h: about USD 2.20 (limit 3.50). Storage and traffic charges are not included.
