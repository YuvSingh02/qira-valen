# Cost tracking

Instance 67773031, RTX PRO 5000 Blackwell 48 GB, $0.734/hour (rate given by the owner).

| Step | GPU box time | Cost | Downloads |
|---|---|---|---|
| Step 2: setup + 12 candidates + backup (2026-12-24, approx. 16:49-17:07 UTC) | ~0.3 h | ~$0.22 (estimate: rate x time; excludes storage/bandwidth) | 18.64 GB Krea models |
| Body edit round 1: models + 6 edits + backup (approx. 17:07-17:21 UTC, incl. waiting) | ~0.25 h | ~$0.18 (estimate) | 18.77 GB klein files |
| Round 2: 12 candidates + backup (approx. 17:21-17:28 UTC) | ~0.12 h | ~$0.09 (estimate) | none |
| Body edit round 2 + backup (approx. 17:28-17:41 UTC, incl. idle) | ~0.22 h | ~$0.16 (estimate) | none |
| Master, audit, CCC preflight (approx. 17:41-17:52 UTC, incl. idle) | ~0.18 h | ~$0.13 (estimate) | none (node code only) |
| Dataset batch 1 + QC + backup (approx. 17:52-18:15 UTC, incl. idle) | ~0.38 h | ~$0.28 (estimate) | none |
| Close-up seeds, diagnosis and D1-D6 (approx. 18:15-19:07 UTC, mostly idle or waiting) | ~0.87 h | ~$0.64 (estimate) | none |
| D3+D4 close-up and six dependants + QC (approx. 19:07-19:23 UTC, incl. idle) | ~0.27 h | ~$0.20 (estimate) | none |

- 2026-12-24: soft-light set 1: 166 s generation, about USD 0.03 (idle time not included).

- 2026-12-24: soft-light set 2: 334 s generation, about USD 0.07 (idle time not included).

- 2026-12-24: soft-light set 3: 334 s generation, about USD 0.07 (idle time not included).

- 2026-12-24: final batch: 451 s generation, about USD 0.09 (idle time not included).

- 2026-12-24: expression batch: 334 s generation, about USD 0.07 (idle time not included).

- 2026-12-24: captioning: 100 s of tagging plus about 5 min of setup and an 8.89 GB model download.

- 2026-12-24: LoRA training to step 1500: 1.47 h, about USD 1.08. Evaluation (144 images + sheets): 0.75 h, about USD 0.55. Setup, downloads and resume test: about 0.4 h, USD 0.30. Whole project so far about USD 5.1 (estimate from 16:49 UTC at USD 0.734/h, storage and bandwidth not included).

- 2026-12-25: 24-image age and strength test: about 7.3 min, about USD 0.09 (idle time not included).

- 2026-12-25: GPU stopped about 03:05 UTC. Rental 16:49 to 03:05 UTC, about 10.3 h, about USD 7.50 (estimate at USD 0.734/h). Storage while stopped: USD 1.60 per day.

- 2026-12-25: Phase 9D recreation on RTX 5070 Ti 67897633: 39 images in 12.4 min; setup and downloads about 13 min from 08:46 UTC. Hourly price not recorded, so no cost is given.

- 2026-12-25: Instagram collection V1 on RTX 5070 Ti (USD 0.227/h): 67 photos in about 21 min, about USD 0.08 (idle time not included).

- 2026-12-25: Klein 9B test, nine images on RTX 5070 Ti: 17.4 min generation, about USD 0.07; 25 min with setup, about USD 0.10 (idle time not included).

- 2026-12-25: Klein 9B expression test, three images: 156 s, about USD 0.01 (idle time not included).

- 2026-12-25: V2 dataset, first 40: 66 attempts, 68.6 min generation, about USD 0.26; 73.7 min start to end, about USD 0.28 (review time after it not included).

- 2026-12-26: ten dataset corrections: 31 attempts, 24.5 min generation, about USD 0.09 (idle time not included).

- 2026-12-26: identity audit: no generation; the GPU instance stayed rented at about USD 0.23/h meanwhile.

- 2026-12-26: hair-only edits: 15 generations with Klein 4B, about 2.5 min, about USD 0.01 (idle time not included).

- 2026-12-29: V2 LoRA training on RTX 6000 Ada 68792158 (USD 0.662/h): 17:04 to 20:05 UTC, about USD 1.99 (setup 0.43, training 1.56). Idle time after it, storage and bandwidth not included.

- 2026-12-29: V1 vs V2 evaluation on 68792158: 88 images in 22.5 min; 20:23 to about 21:00 UTC with setup and scoring, about USD 0.41. Idle time 20:05 to 20:23 about USD 0.20.

- 2026-12-29: V2 Instagram test 1 on 68792158: 33 photos, 8.6 min generation, about USD 0.10; about USD 0.22 with prompts, checks and backup.

- 2026-12-29: Post 01 Malibu on 68792158: 19 photos, 228 s generation, about USD 0.04; about USD 0.18 for 21:40 to 21:56 UTC with checks and backup.

- 2026-12-29: Posts 02 to 08 on 68792158: 77 photos, 969 s generation, about USD 0.18; about USD 0.46 for 22:17 to 22:59 UTC with checks and backup.

- 2026-12-30: WAN 2.2 pilot 01 on 68792158: 1,000 steps, 23:35 to 00:59 UTC with setup, two failed launches and backup, about USD 0.93.

- 2026-12-30: WAN pilot 01 checkpoint test on 68792158: 12 stills, 4 videos, 04:01 to 05:26 UTC, about USD 0.94. Idle 00:59 to 04:01 UTC, about USD 2.00.

- 2026-12-30: WAN pilot 02 preparation on 68792158: three speed tests, 16 baseline stills, 05:45 to 06:27 UTC, about USD 0.46.

- 2026-12-30: WAN pilot 02 on 68792158: 3,000 steps, 48 test stills, 2 videos, 06:30 to 11:18 UTC, about USD 3.18 (limit 3.50).

- 2026-12-30: WAN image-to-video preparation on 68792158: compatibility check only, 11:18 to 11:42 UTC, about USD 0.26. No generation. Tests estimated at USD 0.90-1.20.

- 2026-12-30: WAN image-to-video test 1 on 68792158: models downloaded, three clips, measuring, 11:54 to 13:04 UTC, about USD 0.77 (limit 1.50).

- 2026-12-30: Blender motion reference (sunglasses) rendered on 68792158: 14:26 to 14:47 UTC, about USD 0.23.

- 2026-12-30: Wan Animate 2 test 1 on 68792158: setup, start photo, one 5 s preview, checks and backup, 14:49 to 15:13 UTC, about USD 0.26 (limit 1.00).

- 2026-12-30: Wan Animate 2 test 2 on 68792158: face comparison, Blender re-render, start photo 2, one 5 s preview, backup, 15:24 to 15:42 UTC, about USD 0.20 (limit 0.25).

- 2026-12-30: Wan Animate 2 test 3 on 68792158: start photo 3, Blender arm layer, one lost run, one preview, finishing, backup, 15:48 to 16:04 UTC, about USD 0.17 (limit 0.20).

- 2026-12-30: Final sunglasses video 720x1280 30 fps on 68792158: Blender render, start photo 4, one Wan run, finishing, checks, backup, about 39 min, about USD 0.43 (limit 0.50).

- 2026-12-30: 10-second continuity test, Stage A (480x848) on 68792158: Blender movement, three 10-second section runs, frame rate tests, finishing, backup, about 68 min, about USD 0.75 (limit 1.00).

- 2026-12-31: 10-second video, Stage B (720x1280, 30 FPS and interpolated 60 FPS) on 68792158: grip and smirk test, two full-size sections, finishing, checks, backup, about 94 min, about USD 1.03 (limit 1.25).

- 2026-12-31: GRWM Reel, full-body movement test (sway, turn) on 68792158: six start photos, two Blender clips, two previews at 576x1024, 1,187 s, about USD 0.22 (limit 0.40). Idle time during preparation not included.

- 2026-12-31: GRWM Reel, Stage A complete (low resolution, 22 shots) on 68792158: 20:29 to 23:17 UTC including idle time, planning and the movement test, about USD 1.86 (limit 2.25).

- 2026-12-31: GRWM Reel, Stage B final (720x1280, 23 shots, 30 FPS and interpolated 60 FPS) on 68792158: 23:17 to 02:36 UTC including idle time and five repeated runs, about USD 2.20 (limit 3.50).
