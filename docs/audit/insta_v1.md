# Instagram collection V1 (2026-12-25)

**67 photos, one attempt each, nothing regenerated: 49 READY, 13 REVIEW, 5 REJECT.** Pilot (Post 01) had 5 of 7 ready, so the run continued. **Gate: owner review.**

One reviewer's visual judgement (Claude): every photo seen at 640 x 800 px plus a face crop beside C5, and eight doubtful details enlarged; not every photo was opened at full resolution, so small faults may remain. Per-photo verdicts and notes: `insta_v1_qc.json`.

| Carousel | Ready | Review | Reject |
|---|---|---|---|
| 01 Miami Beach | 5 | 05, 07 | |
| 02 New York coffee | 5 | 06 | |
| 03 Hotel | 3 | 02 | 03 |
| 04 Poolside | 5 | 07 | 05 |
| 05 Fitness | 4 | 02, 05 | |
| 06 Golden hour | 5 | | 04 |
| 07 Street fashion | 3 | 03, 04 | 01 |
| 08 Dinner | 2 | 01, 02 | 04 |
| 09 Sunday | 6 | | |
| 10 Aspen | 7 | | |
| 11 Nightclub | 4 | 03, 04 | |

## Findings
- **Identity:** no drift found where the face is visible. Not judgeable in 01-05, 01-06 and 06-02; the two hand-only photos show no face.
- **Age:** about 28-33 to the eye, not 25; strongest with wide smiles at 0.96.
- **Skin:** real texture; freckles stronger than C5 in direct sun, although not requested.
- **Body:** natural and consistent; not measured here. Earlier benchmarks found it slimmer than C5, mainly at the hips.
- **Requested full-body framing:** feet visible in most full-length shots; missed in 06-04 (reject) and 04-07.
- **Continuity:** clothes mostly hold. Misses: ponytail in 05, dress neckline in 08-01, wrong clothes in 08-04, small changes in earrings, bags and rooms.
- **Text:** invented lettering in 01-05, 02-06, 07-04, 08-02, although "no text or logos" was in every prompt.
- **Expressions:** laughs, looking away, down and closed eyes all worked; four requested toothy smiles or grins came out closed (02-06, 04-05, 05-06, 08-05).

## What was run
Krea 2 Turbo FP8, Qira checkpoint 1500 at 0.80 (11 close-ups) or 0.96 (56), Elusarca 0.60, 8 steps, CFG 1, er_sde/simple, grain 0.02, 1024 x 1280, 67 different seeds. Prompts, seeds and continuity records: `configs/insta_v1.json`.

- **Decisions made without asking:** the hand-only photos 02-05 and 08-04 have no trigger or identity text (both LoRAs stayed on); the earlier closing sentence lost "visible pores" and "small natural blemishes", because the brief asks for no added imperfections; no pose guidance was used.
- **Proof:** all 67 sent jobs checked; only prompt, seed, character strength and file name differ. Model and LoRA checksums verified before both runs; 67 loads with 256 patches attached, 0 unloaded keys, 0 out-of-memory errors.
- **Time:** 927 s of generation (12-18 s per photo in the pilot), about 21 min including saving and checks. At USD 0.227/h that is about USD 0.08, bandwidth and idle time not included.
- **Backup:** private HF `instagram_collection_v1/` and `instagram_collection_v1_evidence/`. Checksums: `configs/insta_v1_images.sha256`.
