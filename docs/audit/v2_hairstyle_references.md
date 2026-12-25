# V2 hairstyle references (refined)

Status: awaiting visual approval. No dataset generation, no training.
**These are references only. Do not add the five near-identical images to the training dataset automatically.**

Script: `scripts/v2/hair_refine.py` (`run_refine.sh styles c`, then `run_refine.sh final a a`). Private store: `v2/hairstyle_references`.

| Reference | Method | Result |
|---|---|---|
| 1 Original wavy | byte copy of the front master | identical file, primary identity reference |
| 2 Straight | new klein 4B render from a hand-painted strand guide (start .984) | streaks and plate-like sides gone |
| 3 High ponytail | pixel repair only | temple smudge gone, brow ends redrawn, very faint baby hairs |
| 4 Messy bun | pixel repair only | bun unchanged; temple, brow ends, jaw edge repaired |
| 5 Wet | new klein 4B render from a strand guide (start .96), gaps filled | bright gaps mostly gone, combed texture on the scalp |

Checks on the PNG files: 24,316 locked pixels, 0 changed in all four edits; 0 changed pixels outside the edit masks; the lowest changed row is 652, so the 1,059 rows below are identical to the master; all four master hashes unchanged.
Strap mean RGB in 3/4/5: 28/60/131 before, 41/58/121 after; master top 45/65/138.

Known limits: brow tails outside the locked area are redrawn; faint brown line at the right outer cheek; straight hair is lighter than the wavy master (mean brightness about 50 against 38); wet hair is lighter on the scalp than behind the neck, with a faint warm strip at the left temple and a slightly rough right ear edge; bun hairline at the left temple is a little hard; small shoulder-edge marks inherited from the hair removal.
