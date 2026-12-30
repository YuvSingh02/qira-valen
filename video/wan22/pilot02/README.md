# WAN 2.2 pilot 02

**Status: prepared and speed-tested on 2026-12-30. Full training NOT started, it needs the owner's approval of the cost.**

## Changes against Pilot 01
| | Pilot 01 | Pilot 02 |
|---|---|---|
| Resolution | 512 | 768 |
| Steps | 1,000 (about 500 per expert) | 3,000 (about 1,500 per expert) |
| Base weights | Comfy 8-bit, substituted by the toolkit | the repo named in the config (`use_comfy_weights: false`) |
| Compression | 4-bit | 8-bit |
| Experts | swapped in and out | both stay on the GPU |
| Checkpoints | 4 | 12, every 250 steps |
| Previews | 2 at 512 x 640 | 2 at 768 x 960, every 500 steps |

Everything else is the same: rank 32, LR 1e-4, batch 1, switch every 10 steps, same 36 photos, same `run_wan.py`. Several things change at once, so an improvement cannot be traced to one of them.

## Compatibility
- Substitution is off: the logs of all three tests hold no line about shipped 8-bit weights. The first load downloaded the named bf16 repo (57 GB) and its text encoder (11 GB).
- Loss finite, LoRA pair saved and preview made in every test. AI Toolkit `5686b55`, unmodified.

## Speed test (40 steps each, 768 px, steps 10 to 40 timed)
| Setup | s per step | Highest GPU memory, of 49.1 GB | 3,000 steps |
|---|---|---|---|
| **8-bit, both experts on the GPU (chosen)** | **3.73** | 38.8 GB | 3.1 h |
| 8-bit, swapped | 4.37 | 22.1 GB | 3.6 h |
| Full precision, swapped | 5.07 | 35.8 GB | 4.2 h |

About 1 GB of the memory belongs to the idle Krea ComfyUI. Memory was read about every 0.5 s, so a very short peak could be missed.
The seconds-per-step field in the raw results of the first two tests is wrong (it counted loading bars); `speed_read.py` reads the training bar.

## Cost estimate for the full run at USD 0.662/h
| | Minutes |
|---|---|
| Loading | 5 |
| 3,000 steps | 187 |
| 7 preview rounds | 13 |
| Overfitting test, 6 checkpoints x 8 stills, scoring | 30 |
| Two videos with the chosen checkpoint | 36 |
| Review, backup, report | 15 |
| **Total** | **about 4.8 h, about USD 3.15; expect 3.00 to 3.50** |

Full precision instead of 8-bit: about 1.1 h and USD 0.75 more.

## Overfitting test
Steps 500, 1000, 1500, 2000, 2500, 3000, eight fixed stills each. Rules were written before training, in `score_pilot02.py`.

| | Base WAN, no LoRA | Pilot 01, step 1000 | Pilot 02 |
|---|---|---|---|
| Identity, 5 Qira pictures, distance to master | 0.53 | 0.45 | goal 0.42 or less |
| Leak: another woman, no trigger | 0.70 | 0.61 | reject below 0.55 |
| Similarity to closest training photo, 6 Qira pictures | 0.45 | 0.53 | check by eye above 0.65 |

**What the baseline shows**
- Base WAN with the same description, without any training, already reaches 0.45 in the frontal picture (Pilot 01: 0.47). A good part of the likeness in plain portraits came from the words. Pilot 01's real gain shows in the harder pictures (ski jacket 0.62 to 0.40, serious 0.60 to 0.49).
- Pilot 01 already changes people who are not Qira. The other woman and the man both moved towards the master. Longer training may make this worse.
- One picture per prompt and checkpoint: read trends, not single numbers.

Order: `launch.sh` with `APPROVED=yes`, `backup.py` beside it, then `server.sh`, `eval_pilot02.py 500 1000 1500 2000 2500 3000`, `score_copy.py`, `score_pilot02.py`.

## Unchanged
Pilot 01 checkpoints, optimizer and base files, both Krea LoRAs and the toolkit checkout have the same hashes as before. Pilot 02 uses `/workspace/qira-wan02`, tests `/workspace/qira-wan02_test`.

Preparation cost: 05:45 to about 06:35 UTC, about USD 0.55.
