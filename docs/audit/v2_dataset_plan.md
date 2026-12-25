# Qira V2 dataset plan (2026-12-25)

Status: **plan only, waiting for the owner's approval.** No image generated, no dataset changed, no training.
Rows: `configs/v2_dataset_plan.json`. Builder and balance checks: `scripts/v2/dataset_plan.py`. All requested hairstyle, framing and clothing numbers are met; neutral is 9 instead of 12 because 3 rear views are marked not visible.

## Recommendations that differ from the brief
1. Plan 60, generate in three stages: 10 pilot, 30 core, 20 extended. Decide after 40 good images whether the last 20 add anything.
2. Make and approve five clean anchors first: open smile, left and right three-quarter head, left and right profile. C5 shows none of these.
3. Do not use side and three-quarter Candidate 2 as model input: they contain Klein 9B pixels and were mirrored.
4. Use the V2 front master, not C5, as model input: same face, no Klein 9B body pixels. C5 stays the visual target.
5. Main generator: our direct Klein 4B graph. CCC 4.01 on 4B loads but has never been run; compare it on two pilot scenes.
6. Captions name the hairstyle this time. V1 left it out and the LoRA tied waves and bangs to the trigger.
7. No V1 image in the dataset while the licence question is open. The V1 LoRA is not used to make V2 images either.
8. Train to about 2,500 to 3,000 steps, saving every 250. V1's best was step 1,500 with 36 images (about 42 steps per image).

## Workflow
Anchors, then per scene: (1) whole picture with Klein 4B from hairstyle, body and angle references; (2) face pass at higher resolution on wider framings, newly drawn, never pasted pixels; (3) automatic checks for duplicates and size; (4) review against C5 at full size; (5) owner decision; (6) caption from the finished picture.

## Pilot gate
10 scenes, 6 tries each. Continue only if at least 7 scenes give one image that passes identity, body, hands and hairstyle, including at least one profile and one bare-forehead scene. Otherwise stop and report.

## Estimates
253 planned tries plus 40 for anchors and about 70 extra: about 360 (range 250 to 570). About 2 h of generation (0.8 to 5.5), USD 0.46 (0.19 to 1.26); about USD 1.80 with 6 h of waiting. Assumption: 20 s per try over two passes; measured single passes took 4.5 to 7 s. Training is separate: a 32 GB or larger GPU, earlier estimate 3.5 to 4 h and about USD 2.60 to 2.90 at USD 0.734/h.

## Licence note
Klein 4B is Apache 2.0. Klein 9B material stays flagged under Q-R1. Not legal advice.
