# WAN 2.2 image-to-video, test 1 against Pilot 02 (step 1,500)

**Result: image-to-video from our Krea photos looks clearly more real than Pilot 02 in skin and walking motion. The measured likeness is not better in the head turn, slightly better in the walk. Two of the three clips get visibly brighter and lose skin detail. Not ready for posting without fixing that.**

No training. No character LoRA. One attempt per clip, all three kept, nothing regenerated.

## Setup
Mick-style settings on the image-to-video models (`README.md`, `tests.json`, `run.py`): 8 steps, res_2s/beta57, split at 3, CFG 1, NAG on the low-noise model, speed LoRA (lightx2v I2V, 0.6) and skin LoRA (Instareal, 0.7/0.6). 832x1040, 81 frames, 16 fps, first 3 frames trimmed (4.9 s). All model files matched the public sha256. The only LoRA keys not loaded belong to image layers that WAN 2.2 does not have.

| Clip | Start photo | Seed | Time | GPU memory peak |
|---|---|---|---|---|
| Head turn | Post 01 / 01 | 91001 | 961 s | 46.1 GB |
| Walking | Post 02 / 02 | 91002 | 969 s | 46.1 GB |
| Natural movement | Post 03 / 08 | 91003 | 967 s | 46.1 GB |

## Read this comparison with care
Pilot 02 was text-to-video with other clothes, places, light and seeds, at 640x800. It has no natural-movement clip, so test 3 has no counterpart. One clip per type. The numbers show a direction, not proof.

## Face (distance to the V2 master, front frames, lower = closer; noise about 0.05)
| | Pilot 02 head turn | I2V head turn | Pilot 02 walking | I2V walking | I2V natural movement |
|---|---|---|---|---|---|
| Start photo itself | - | 0.45 | - | 0.43 | 0.36 |
| Mean | **0.40** | 0.49 | 0.53 | **0.51** | 0.40 |
| Worst | **0.47** | 0.56 | 0.61 | **0.56** | 0.47 |
| Mean distance to its own start face | 0.29 | 0.34 | 0.32 | 0.31 | 0.35 |
| Last frame to its own start face | **0.12** | 0.31 | 0.30 | 0.32 | 0.46 (turned) |

- The clip starts from the photo's likeness and moves away from it a little, so a photo that is close to the master matters most: test 3 used the closest photo and has the best I2V value.
- "Own start face" is the photo for I2V and the first frame for Pilot 02, so that row slightly favours Pilot 02.
- Head turn: she ends with a smile that was not requested, which raises the distance. By eye it is the same woman throughout.
- Walking: frames 62 and 64 were wrong detections (a wall, not the face) and are left out of the table. With them the mean is 0.52 and the worst 0.80.

## Skin
- By eye I2V is clearly better: freckles, pores and uneven tone at the start, against smooth, make-up-like skin in Pilot 02.
- It fades. Fine detail (own measure): head turn 2.9 in the photo, 2.3 in the clip; natural movement 2.6 in the photo, 1.8 at the start, 1.6 at the end; walking 2.5 in the photo, 2.5 at the start, 2.2 at the end.
- The number does not show the advantage over Pilot 02 (2.0 to 2.3 in the head turn). That judgement is by eye.

## Brightness fault
Mean picture brightness (0-255), first frame to last: head turn 149 to 176, natural movement 153 to 190, walking 117 to 117. Trimming three frames removes the jump, not the slow rise. In the armchair clip the skin and satin look washed out at the end. Cause not tested.

## Body
- Walking: natural and stable in every frame viewed. Leg to torso ratio 1.53 (spread 0.11), Pilot 02 1.34 (spread 0.13). Different camera angles, so the two values cannot be compared with each other, only their stability.
- Feet stay in the frame for the whole walk. In Pilot 02 they leave it.
- Natural movement: hands have five fingers in the frames viewed, proportions stable.
- Not measured against the V2 body references.

## Motion
- Walking: the best clip. Heel first, legs alternate, bag and blazer move with her, and the street really recedes (background about 12% smaller at the end). Small faults: a sunny patch on the road disappears, more leaves and a second car appear.
- Head turn: natural turn, two blinks, hair and earrings follow. The turn goes to about profile, further than the three-quarter view asked for.
- Natural movement: hand moves to the armrest believably. Mouth opens for about a second and a half (not requested), and she ends looking down.
- Judged from frames and numbers, not by watching playback.

## Verdict
| | Better |
|---|---|
| Facial consistency | Head turn: Pilot 02 by numbers. Walking: about equal, I2V slightly ahead |
| Skin realism | I2V by eye |
| Body proportions | Both natural, I2V keeps the feet |
| Motion quality | Walking: I2V. Head turn: equal |

Suggested next step (not started): same three photos and seeds with the official settings, no speed or skin LoRA, to see whether the brightening and the fading come from those LoRAs. About 100 minutes, about USD 1.10.

## Deleted before the run
Only `models--ai-toolkit--Wan2.2-T2V-A14B-Diffusers-bf16` (public WAN text-to-video model). Before deleting: all 10 files matched the public repository by hash, no login needed to download it, no links from anywhere else. A file list of the whole workspace before and after shows no trained LoRA, dataset or backup removed or changed.

## Cost
11:54 to 13:04 UTC, 70 minutes at USD 0.662/h: **about USD 0.77** of the approved 1.50 (storage and bandwidth not included). Measured from the start of this run; preparation before that was USD 0.26.

## Backup
Private `yuvraj1205/qira-valen-private`, folder `qira_v2/video/wan22/i2v_test1/`: final clips, all 243 raw frames, comparison videos and sheets, exact workflows sent, start photos, logs, scripts. 307 files, every hash compared with the remote record, none different. Repository private. Public models are not copied. GitHub holds only text.
