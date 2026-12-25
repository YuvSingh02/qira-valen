# Swimwear benchmark (2026-12-25)

9 images, one attempt each: checkpoint 1500 at 0.80, 0.96, 1.00, no Elusarca, 8 steps, seed 2612291, 960x1280; front, side, three-quarter. Owner's prompt with "Qira" replaced by the trigger, plus one view and one framing sentence (`configs/swim_benchmark.json`). Proof: only strength and view text differ. **Gate: owner review.**

| Front view | Bust / waist | Hips / waist |
|---|---|---|
| C5 (clothed) | 1.25 | 1.55 |
| 0.80 | about 1.19 | about 1.39 |
| 0.96 | about 1.20 | about 1.39 |
| 1.00 | about 1.23 | about 1.42 |

Read by eye from the sheet, about +/- 0.05, one seed, different clothing from C5: weaker evidence than `body_benchmark.md`, but the same picture.

- **Face:** consistent with C5 in all views where it is visible. Looks about 29-33, older than 25, clearest at 0.96 and 1.00. In side/0.80 the face is cut above the nose, so identity cannot be judged.
- **Body:** natural and consistent between views; hips remain narrower than C5. Moderate bust in side view. C5 has no side or three-quarter view to compare with.
- **Clothing, light, background:** same blue bikini, soft light and plain wall in all 9. The unpadded top shows faint contours through the fabric.
- **Framing missed in all 9:** cropped at mid-thigh, not the knees.
- **Side view is not a true profile:** face is in profile at 0.96 and 1.00, the torso is still turned slightly to the camera.
- **Three-quarter view:** correct body angle; she looks past the camera.
- **Anatomy and skin:** no faults seen; realistic texture, slight grain.

Backup: private HF `evaluation/swim_benchmark/`.
