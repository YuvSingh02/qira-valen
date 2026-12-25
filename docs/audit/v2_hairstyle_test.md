# V2 controlled hairstyle and identity test (2026-12-25)
Status: **waiting for the owner's visual approval**. Masters, V1 untouched. No dataset, no training. Klein 4B, 4 steps, masked; source: approved V2 front master.
| Check | Result (styles 2-5) |
|---|---|
| Locked face (22,399 px, 95% of the visible face) | 0 changed pixels |
| Outside the edit mask | 0 changed pixels |
| Rim, 5% of the visible face, up to about 4 px wide | changed: old hair shadow replaced |
| Forehead, bun and wet vs ponytail | max difference 6 and 3 of 255; straight shares 86% exactly, rest is under hair |

Reconstructed (never visible in the master): forehead sides, hairline, outer brow tails, ears, sides of neck, shoulder tops, straps. The central forehead strip between the fringe was also redrawn, because fringe shadow and strands crossed it.
Independent judgement, 1-10 (Claude's own, visual)
| Style | Hair accuracy | Facial consistency | Realism |
|---|---|---|---|
| Straight, middle part | 9 | 9 | 7 |
| High ponytail | 9 | 8 | 7 |
| Messy bun | 8 | 8 | 8 |
| Wet, slicked back | 9 | 7 | 7 |

Reading: identical facial pixels still look noticeably different once the forehead is exposed, so hairstyle alone explains part of the "different person" effect. This does not prove the V1 LoRA kept the face in earlier tests; those faces were generated from scratch.
Flaws: soft smudge at one temple (clearest in the ponytail), outer brow tails slightly wispy, faint old hair-shadow on the cheeks, pale streaks in the straight hair, bright gaps in wet strands, straps slightly brighter than the top.
Images: private HF `v2/hairstyle_test`.
