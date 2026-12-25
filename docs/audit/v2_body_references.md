# V2 body references: front, side, back (2026-12-25)
Klein 4B, 4 steps, 1216x1712, start from the Krea-only twin. Status: **waiting for user approval**. No dataset, no training. V1 and C5 untouched.
Selected: `front_K` (seed 2612811), `side_C` (2612823), `back_C` (2612823). 20 images were generated in total (12 front in three rounds, 4 side, 4 back); all are kept.

Method: a painted guide body sets the outline; references = guide + twin (front) or guide + front_K (side, back). Sampling starts at noise 0.97-0.98, so the outline is followed. The same guide without the twin reference stayed looking painted.
| Approx. width at the same scale, px | C5 | Front | Change |
|---|---|---|---|
| Bust | 367 | 391 | +7% |
| Waist | 294 | 313 | +6% |
| Hips | 480 | 529 | +10% |

C5 is clothed and hand-measured, so treat these as estimates. The waist looks defined because bust and hips grew; it is not narrower than C5.
Front: head and hair pixels 0 difference from the twin at the same scale. Side and back heads are generated, so identity there is a visual judgement only.
Flaws: side fringe blunter and hair straighter than C5; side top has a small V notch the front lacks; faint blue tint on the front inner arm; slight wall colour difference between views; faint line along the window frame.
Images: private HF `v2/body_references`.
