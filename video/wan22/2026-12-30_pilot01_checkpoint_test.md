# WAN 2.2 pilot 01: steps 750 and 1,000 compared (2026-12-30 UTC)

**Result: step 1,000 is the better candidate, by a small margin. Movement is stable in both. She looks related to Qira rather than being a dependable match, and skin is too smooth. Not ready for production. No training was done.**

## Test
Six stills (768 x 960) and two videos (640 x 800, 81 frames, 16 fps, 5 s) per checkpoint. Same prompts, seeds and settings; only the LoRA pair changed. 30 steps, euler/simple, CFG 3.5, shift 8, switch from high to low noise at step 16 (noise level 0.875, the training boundary), LoRA strength 1.0, WAN's default negative prompt. All 400 LoRA layers attached. One attempt each, nothing regenerated. Prompts and seeds: `eval/run_eval.py`.

## Identity
dlib distance to the approved V2 master, lower is closer. Rough guide with about 0.05 noise. Profiles score high by nature.

| | 750 | 1000 |
|---|---|---|
| Frontal | **0.44** | 0.48 |
| Three-quarter | 0.44 | **0.42** |
| Laughing | 0.49 | **0.42** |
| Serious | 0.59 | **0.49** |
| Full body | **0.50** | 0.56 |
| Profile (not comparable) | 0.64 | 0.64 |
| Mean without profile | 0.49 | 0.47 |
| Head turn, mean of front frames | 0.48 | **0.45** |
| Walking, mean | **0.53** | 0.58 |

- The means differ by less than the noise. 1,000 is ahead in the laughing and serious stills and the head turn; 750 in the full body and walking shots.
- Walking faces are only 53 to 76 pixels high, too small for a firm reading.
- By eye: hair, bangs and face shape are close. The face is smoother and more generic than the master: freckles and fine lines are gone, eyes are a brighter green. The serious still at 750 looks like someone else.
- Naming "parted curtain bangs" in the prompt fixed the blunt fringe of the training previews in most stills. Both videos still show a mostly blunt fringe.

## Temporal stability
| | Head turn 750 | Head turn 1000 | Walking 750 | Walking 1000 |
|---|---|---|---|---|
| Face found (every 4th frame) | 21 of 21 | 21 of 21 | 21 of 21 | 21 of 21 |
| Range of distance to master, front | 0.44 to 0.53 | 0.44 to 0.50 | 0.45 to 0.68 | 0.51 to 0.69 |
| Last face against first face of the clip | 0.16 | **0.13** | 0.35 | **0.32** |
| Largest brightness jump, of 255 | 0.7 | 0.8 | 1.1 | 0.9 |

- Head turn: smooth, she returns to the same face, no flicker or warping seen in the frames checked. She reaches a deep three-quarter view, not a full profile.
- Walking: legs alternate and arms swing plausibly, no extra limbs seen. The same walk in both clips.
- Checked on still frames and numbers, not by watching playback.

## Realism
- Good: light, fabric, hair movement, hands at this size.
- Weak: plastic skin in all stills, over-bright eyes.
- Full-body stills: both show an odd view from above with a large head and small legs. Not usable.
- Walking: feet leave the frame, she walks on the road instead of the pavement, smiles although "neutral" was asked, and wears a watch nobody asked for.
- No test without the LoRA was made, so it is not known how much of the smooth skin comes from WAN itself.

## Why the base model differed from `train.yaml`
**Cause found.** `train.yaml` names `ai-toolkit/Wan2.2-T2V-A14B-Diffusers-bf16`. AI Toolkit has a fixed table (`toolkit/models/v2/diffusion_models/wan.py`, lines 70 to 76) that replaces this name with `Comfy-Org/Wan_2.2_ComfyUI_Repackaged`, 8-bit files. For WAN 2.2 T2V the 8-bit file is the only entry, so it is always taken. The log shows only "Dequantizing shipped float8_e4m3fn weights". The table came with the toolkit's model rewrite of 27 to 29 August 2026; the example our config follows is from August 2025 and still names the old repo. Not a mistake in our config.

**Effect measured** on 84 layers of the low-noise expert, mean difference from the bf16 weights:

| Weights | Difference |
|---|---|
| Comfy 8-bit | 2.7% |
| bf16, then 4-bit (what `train.yaml` implies) | 8.8% |
| Comfy 8-bit, then 4-bit (what ran) | 9.2% |

The 4-bit setting costs far more than the 8-bit source. Unlikely to explain the weak likeness; not proven by a training comparison.

**To use the named repo:** add `use_comfy_weights: false` under `model_kwargs`. About 57 GB instead of 29 GB to download. With 48 GB of memory and a 15.6 GB peak, a lighter setting than 4-bit is probably the more useful change; not tested.

## Cost
04:01 to about 05:32 UTC, about 91 min, **about USD 1.00** at USD 0.662/h. Stills about 30 s each, videos 17.7 min each. The instance also stood idle from 00:59 to 04:01 UTC, about USD 2.00.

## Files
Private: `yuvraj1205/qira-valen-private`, `qira_v2/video/wan22/pilot01_eval/` (stills, all frames, videos, sheets, measurements, sent jobs, logs), compared by hash. The Krea LoRAs and the toolkit checkout are unchanged; a second ComfyUI on port 8399 was used and stopped.
