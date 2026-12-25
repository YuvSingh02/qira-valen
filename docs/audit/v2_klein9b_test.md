# Klein 9B FP8 in Mick's CCC 4.01 on the RTX 5070 Ti (2026-12-25)
Status: **nine of nine images made, waiting for the owner.** No dataset, no training, no new GPU.

**Hardware: passes, no offloading adjustment needed.** Peak card memory 15,861 of 16,303 MiB (whole card); process RAM up to 5.9 GiB; container 21.2 GiB including reclaimable file cache (limit 21.2 GiB); 0 out-of-memory events. First image 157 s with loading and CCC's own close-up; round 1 147 s; rounds 2 and 3 98 to 99 s. Little headroom: larger pictures or more references may fail.

**Setup:** original CCC graph, pass 2701, consistency LoRA 0.35, IdentityGuidance 0.3, guidance 4, euler, 20 steps, STYLE empty. Changed: input = approved hairstyle reference, canvas 1024x1280, scene text, seed. Round 1: CCC draws its own close-up. Rounds 2 and 3: approved right three-quarter (005, 036) or wet head crop (008) in that slot. Files verified by sha256.

| Image | Verdict |
|---|---|
| 005 k1, k2, k3 | usable; right angle, relaxed arms; k2 best |
| 008 k1 | rejected: looks clearly older |
| 008 k2 | best; k3 usable, dappled shadow on the face, longer chin |
| 036 k1 | with reservations: orange, older |
| 036 k2 | rejected: seated, head too large |
| 036 k3 | best |

Six of nine usable. All nine cropped at mid-thigh or higher instead of the knees.

**Front-view widths, read by eye on a grid (about 5 % error; pose and camera differ):**
| | hip / waist | bust / waist | hip / head height |
|---|---|---|---|
| V2 master | 1.72 | 1.30 | 1.66 |
| 9B 008 k1, k2, k3 | 1.39, 1.48, 1.57 | 1.18, 1.27, 1.27 | 1.34, 1.31, 1.54 |
| 4B 008 d3 | 1.55 | 1.19 | 1.50 |
Neither model reaches the master's hips. 9B is closer at the bust, not at the hips.

**Not a controlled comparison:** 20 against 4 steps; different texts, poses, bikini colour, framing and references; 4B images were made first and the 9B texts profit from what was learned. 4B was not rerun with the new texts.

Time and cost: 17.4 min generation, about USD 0.07; 25 min from the start of the download to the last image, about USD 0.10 at USD 0.227/h (bandwidth and other idle time not included).
Licence: Q-R1 and Q-R3 apply to all nine images.

## Expression test: 046, 049, 026 (three images, no retries)
Same prompt text, seed and canvas as the 4B picks (checked against the 4B records) and the same approved references, through CCC pass 2702 (close-up slot + face crop; the body picture is not used). Differences left: 20 against 4 steps, consistency LoRA and IdentityGuidance, CCC's own face crop. The 4B images are the best of 3, 2 and 1 attempts; 9B had one attempt each. 52 s per image, peak 15,829 MiB, 0 out-of-memory events, about USD 0.01.

| | Identity | Expression | Age | Photorealism |
|---|---|---|---|---|
| 046 laughter | 4B | both good; 9B stronger, more nose wrinkles | 4B younger | 9B more phone-like; 4B cleaner |
| 049 wink | 9B, slightly (hair and bangs truer) | both good | 4B slightly younger | 9B |
| 026 surprise | even | both good; 9B looks up as asked | 4B clearly younger | 9B more texture, orange cast |

Recommendation: 9B leads for new images, 4B stays as fallback where 9B looks too old. Licence: a dataset with any 9B image carries Q-R1 as a whole, so a mixed workflow does not solve the licence question.
