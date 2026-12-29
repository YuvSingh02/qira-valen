# Instagram Post 01: Malibu beach morning (2026-12-29)

**Result: 7 of 8 slides pass. Slide 04 is an alternate, not a pass. Nothing published, no training, no model or master changed.**

Krea 2 Turbo, verified workflow, V2 LoRA step 1500 at 0.80, 1024 x 1280, no style LoRA. LoRA and trigger off for slides 03 and 06. No face swap, pasting or retouching. Exports are 1080 x 1350 (exact 4:5 scale). Prompts and seeds: `configs/post01_malibu.json`.

| Slide | Attempt | Seed | Tries | Result | Distance to V2 master |
|---|---|---|---|---|---|
| 01 cover | S01_a2 | 610101 | 2 | pass | 0.45 |
| 02 walking | S02_a3 | 610203 | 3 | pass; shirt only hip length, less wind than asked | 0.48 |
| 03 the place | S03_a2 | 610302 | 2 | pass | - |
| 04 selfie | S04_a3 | 610403 | 3 | **alternate: no fisheye curve** | 0.43 |
| 05 quiet portrait | S05_a2 | 610502 | 2 | pass | 0.52 (turned) |
| 06 beach bag | S06_a2 | 610602 | 2 | pass | - |
| 07 looking back | S07_a3 | 610702 | 3 | pass; some dune plants | 0.42 |
| 08 laugh | S08_a2 | 610802 | 2 | pass | 0.37 |

- **19 of 24 generations**, 228 s of generation.
- **Outside the retry rule:** slides 01 and 07 had already been passed when their eyes were seen to be brown instead of hazel-green. Each got one more run with the same seed and only the words "bright hazel-green eyes" added. The earlier versions (S01_a1, S07_a2) are kept. These two runs reuse a seed, so not every attempt has its own seed.
- **Eyes:** hazel-green in 01 and 07; still brown in 04 and dark in the others, so eye colour is not uniform across the carousel. Name the eye colour in every character prompt from now on.
- **Age** reads about 28 to 30 rather than 25 (visual judgement).
- **Face distances** are a rough guide: the same picture measured twice moved by up to 0.05. The lower numbers for the new 01 and 07 are therefore not proof of better likeness.
- **Prompts** are 64 to 97 words, above the 45 to 75 asked, because of the fixed opening and wardrobe.
- **Slide 04:** attempt 1 had a real fisheye but black corners and a clifftop; attempts 2 and 3 came out as ordinary wide shots.
