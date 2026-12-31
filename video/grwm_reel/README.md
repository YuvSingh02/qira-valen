# GRWM Reel, Stage A: how the low-resolution Reel is made
One locked terrace picture, one start photo per outfit stage and distance, one Blender movement per shot, one Wan Animate 2 run per shot, hard cuts. No training.

| Step | Script | What it does |
|---|---|---|
| 1 | `alpha.py`, `plate1.py`, `kr.py` | Empty terrace from the pictures of the turn test; only the thin core she always covered is filled by Krea |
| 2 | `w_wear.py` | All outfit stages, held items, sunglasses and earmuffs on the Blender character |
| 3 | `shots.py`, `w_shots.py`, `drive.sh` | Movement of every shot as a small table, rendered from the one camera (`ref`, `look`, `drive`) |
| 4 | `refs.py`, `kr.py`, `matte.py`, `pick.py` | Start photos with Krea V2 inside a mask, person cut out onto the terrace, sheet with face distances |
| 5 | `face_place.py`, `tint.py`, `recolor.py` | Approved face on front photos, small colour corrections for continuity |
| 6 | `select.json`, `wanq.py` | Chosen photo per shot, all runs in a queue with a cost stop |
| 7 | `shot_check.py`, `zoom.py`, `edit.py`, `cuts.json` | Checks and the edit |
| 8 | `backup_a.py` | Private backup, every hash compared |

"Close" shots use the same camera position with a 1.8x tighter crop of the same picture; she also stands 30 cm nearer. The camera itself never moves.


## Stage B (final, 720x1280)
Same steps with new scripts: `shotsB.py` (movements), `refsB.py`, `matteB.py`, `hipband.py`, `legfix.py` (start photos), `selectB.json` + `wanqB.py` (queue with cost stop), `cutsB.json` + `finB.py` (edit, 60 FPS, snow, breath), `checkB.py`, `backup_b.py`, then `verify_b.py`. Clothes that must stay the same are the same pixels in every start photo. Results: `2026-12-31_stageB_final_report.md`.
