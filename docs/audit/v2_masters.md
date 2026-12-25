# Qira V2 master references (2026-12-25)
Status: **waiting for the owner's final visual approval**. No dataset, no training. V1 and C5 untouched.
Files (private HF `v2/master_references/final/`): `QIRA_V2_master_front|three_quarter|side|back.png` (1216x1712), both sheets, `background_plate.png`, `report.json`.

| View | Built from | Changes |
|---|---|---|
| Front | front_K | blue tint on inner arms removed, small marks removed, grain matched; face and hair 0 difference from the Krea-only twin |
| Three-quarter | new, tq_C + face pass C2 | guide combines approved front widths and side depths row by row |
| Side | side_C + head Q + top blend_5 | curtain bangs, wavy hair, rounded scoop neckline; body otherwise kept |
| Back | back_C, not regenerated | background, tone and small marks only |

All four share one background plate. Klein 4B, 4 steps; 59 small generations (mostly head or top crops). Row widths before/after, px: front bust 504/501, waist 310/309, thigh 469/467; side 301/298, 185/183, 206/204; back 378/373, 304/300, 473/471 (bust rows can include the arms).

Known inconsistencies
- Hair in the three generated views is smoother and less curly than C5, most visibly at the crown.
- Side and three-quarter faces are generated. C5 has no such view, so likeness is a visual judgement, not a measurement.
- Side head is about 6% shorter than the front head (crown to chin).
- The bikini top's under-cup panel is not visible from the side; the back band and side strap are thinner in the side view.
- Three-quarter: slight vertical lines between the brows, gaze past the camera, faint mottling on the thighs.
- Edges are a computed cut-out: a few hair edges are a little hard at 100%, and there is a tiny pale speck beside the waist in the three-quarter view.
Method note: V1 images qira_18/19 were used for comparison only, never as model input.
