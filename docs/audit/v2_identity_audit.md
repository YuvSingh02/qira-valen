# V2 strict identity audit

Date: 26 December 2026. 39 images, latest corrected versions (`accepted40_v2`, without open image 047).
No generation, download, training or dataset change was made.

## Result

| Grade | Count | Images |
|---|---|---|
| A, strong match | 10 | 001, 019, 020, 023, 025, 030, 043, 046, 050, 056 |
| B, lean keep | 9 | 002, 006, 008, 013, 035, 037, 051, 054, 060 |
| B, lean drop | 12 | 003, 024, 026, 027, 029, 034, 039, 040, 049, 052, 053, 057 |
| C, exclude | 8 | 005, 010, 011, 015, 016, 018, 036, 044 |

Recommended for training now: 10, of which 043 is a rear view with no face. Maximum if the owner approves every lean-keep image: 19. 006 and 035 also need a small retouch first (thigh marks, ghost ear).

## Method

Faces were aligned with one uniform scale (eye line to mouth = 190 px), roll corrected except in profiles, no stretching. Every image was compared at full resolution with the reference of the same angle or hairstyle, then the close calls were compared a second time in mixed order beside V1 faces. Grades are visual judgements. No face-recognition model was used, because that would have needed a download.

## Where identity fails

| Hair | Images | A | C |
|---|---|---|---|
| wavy | 17 | 7 | 1 |
| straight | 7 | 1 | 3 |
| ponytail | 5 | 1 | 1 |
| bun | 6 | 1 | 2 |
| wet | 4 | 0 | 1 |

| Model | Images | A | C |
|---|---|---|---|
| 9B | 21 | 5 | 4 |
| 4B | 15 | 5 | 4 |
| 9B+4B | 3 | 0 | 0 |

- Both models drift. The main split is hairstyle: without the wavy fringe the face changes.
- Likely cause, not proven: every hairstyle reference is a front view with the same soft smile, and every angled reference has wavy hair. For a straight, ponytail, bun or wet image from the side, or with a neutral face, the model has to guess.
- 9B tends to age her (024, 029, 049). 4B tends to smooth and rejuvenate her (027, 040, 053, 057).

## Per-image table

✓ good, ~ partly, ✗ off, – not visible. Order: eyes, nose, jaw/chin/cheeks, lips, forehead/brows/hairline, geometry, age, skin, body.

| ID | Model | Hair, view | Grade | Eye | Nose | Jaw | Lips | Brow | Geom | Age | Skin | Body | Reason |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 001 | 4B | wavy, front | A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Eyes, nose, jaw, lips and smile crease all match. It nearly repeats the master photo (same pose and wall), so it adds little variety. |
| 002 | 9B | ponytail, left profile | B keep | ~ | ~ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Nose is a little shorter with a rounder, more upturned tip than the approved profile, and the eye is paler. Lips, chin, moles and body match. |
| 003 | 9B+4B | wavy, right profile | B drop | ✓ | ✗ | ~ | ✓ | ✓ | ~ | ✓ | ~ | ✓ | Nose hump and drooping tip go clearly beyond the approved profile, and the chin is shorter. The face is small and was heavily corrected. |
| 005 | 9B | straight, right 3/4 | C | ~ | ✗ | ~ | ~ | ✓ | ✗ | ✓ | ~ | ✓ | Short, small nose, narrower face and flat lips do not match the right three-quarter reference. Eyes are blurred. The body is good, the face is not her. |
| 006 | 9B | wet, rear | B keep | – | – | – | – | – | – | – | – | ✓ | Back, waist and hips match the back master. Scar-like marks on both thighs are generation errors that could be learned as part of her. |
| 008 | 9B+4B | wet, front | B keep | ✓ | ✓ | ~ | ✓ | ✓ | ~ | ✓ | ~ | ~ | Eyes, brows and nose match well. Lower face is narrower and freckles are stronger. Body is more athletic, with squarer shoulders and slimmer hips than the master. |
| 010 | 9B | ponytail, left 3/4 | C | ~ | ✗ | ✗ | ✗ | ~ | ✗ | ✗ | ~ | ✓ | Different woman: wider nose, narrow smile, sharper jaw, lighter brown hair, and she looks over 30. |
| 011 | 4B | wet, front | C | ✗ | ~ | ~ | ~ | ✓ | ~ | ✓ | ✗ | ✓ | Waxy skin with yellow and pink patches, two differently coloured eyes (grey and violet-brown), and a rounder nose and chin. |
| 013 | 9B | wavy, right 3/4 | B keep | – | ✓ | ~ | ✓ | ✓ | ✓ | ~ | ~ | ✓ | Laugh, teeth and cheeks fit her. Eyes are nearly closed, so eye shape can't be confirmed, and cheek lines make her look a little older. |
| 015 | 9B | wavy, left 3/4 | C | ✓ | ✗ | ✗ | ~ | ✓ | ✗ | ~ | ✗ | ✓ | Short, upturned nose instead of her longer straight one, a harder jaw and hollow cheek, and blotchy red patches on the skin. |
| 016 | 4B | bun, front | C | ✗ | ✗ | ~ | ~ | ~ | ✗ | ✓ | ~ | ~ | Eyes are lowered and dark, the phone covers the chin, the nose tip is heavier and the face narrower. Too little of her is recognisable. |
| 018 | 4B | bun, right 3/4 | C | ✗ | ✗ | ✗ | ~ | ✗ | ✗ | ✓ | ~ | ✓ | Different woman: shorter, fuller nose, rounder cheeks, straighter brows, darker eyes. A pale patch edge is visible on the cheek. |
| 019 | 9B | straight, left profile | A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Lips, chin, brow and mole match the left profile. Nose bridge is slightly straighter, within normal variation. |
| 020 | 4B | wavy, left 3/4 | A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | Nose, eyes, jaw and hairline hold up even with a strong frown. The small print on the cup is garbled. |
| 023 | 9B | wavy, front | A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | Eyes, nose, lips and jaw match. Proportions fit her neutral face. Skin is a little more textured than the master. |
| 024 | 9B | straight, left 3/4 | B drop | ✓ | ~ | ~ | ~ | ~ | ~ | ✗ | ~ | – | Looks about 35: heavier brow, wider nose, deeper folds. Eye colour and smile crease are right. |
| 025 | 4B | bun, right profile | A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | Nose length, bridge and tip match the right profile closely. Lips, jaw and moles match. Not a full 90 degree profile. |
| 026 | 4B | wavy, front | B drop | ✓ | ~ | ~ | ~ | ~ | ~ | ✓ | ✓ | – | Seen from below, with a slimmer face, flatter nose and fuller lips. Hair and eye colour are hers, face shape is not convincing. |
| 027 | 4B | ponytail, right 3/4 | B drop | ✓ | ✓ | ~ | ~ | ✓ | ~ | ~ | ✗ | – | Paler, smoother and younger, with a longer jaw and fuller lips. The nose is close. Hair is almost black. |
| 029 | 9B | bun, front | B drop | ~ | ✗ | ~ | ✓ | ~ | ~ | ✗ | ~ | ✓ | Looks about 35: small eyes, heavier nose, deep folds and shiny skin. The smile shape is roughly right. |
| 030 | 9B | wavy, left 3/4 | A | ✓ | ✓ | ✓ | ~ | ✓ | ✓ | ✓ | ✓ | ✓ | Nose, brow, jaw and hairline match. Lips are slightly fuller and cheekbones stronger, both normal for her neutral face. |
| 034 | 4B | bun, front | B drop | – | ✗ | ✗ | ~ | ~ | ✗ | ✓ | ✓ | ✓ | Eyes are shut, the nose is broader, the jaw wider and the teeth larger. She could easily be someone else. |
| 035 | 9B+4B | ponytail, front | B keep | ✓ | ✓ | ✓ | ~ | ✓ | ~ | ✓ | ✓ | ✓ | Eyes, brows, nose and hairline match well. A faint ghost ear is visible beside the head, and the face is very small in the photo. |
| 036 | 4B | straight, right 3/4 | C | ✗ | ✗ | ✗ | ✗ | ~ | ✗ | ✓ | ✓ | ✓ | Brown eyes instead of green, broader nose, rounder heavier jaw and fuller lips. Different woman. |
| 037 | 9B | wavy, left 3/4 | B keep | ~ | ✓ | ✓ | ✓ | ✓ | ✓ | ~ | ✓ | ✓ | Nose, smile and jaw fit. Eyes are hazy with little detail, and she looks slightly older. |
| 039 | 9B | straight, right 3/4 | B drop | ~ | ~ | ~ | ~ | ~ | ~ | ✓ | ✓ | ✓ | The hard scowl changes the brow and eyes, the nose is thinner and the jaw shorter. Identity can't be confirmed. |
| 040 | 4B | wavy, front | B drop | ~ | ~ | ~ | ✓ | ✓ | ✗ | ✗ | ~ | – | Narrower face, wider nose tip, rounder eyes, very pale skin. She looks about 20. |
| 043 | 9B | wavy, rear | A | – | – | – | – | – | – | – | – | ✓ | Rear view only. Hair, shoulders and waist fit the back master. The dress hides the hips. It tells training nothing about her face. |
| 044 | 9B | straight, front | C | ✗ | ~ | ✗ | ~ | ~ | ✗ | ~ | ✗ | ✓ | Long thin face, amber eyes, small nose and different teeth. There is also a stray squiggle on the neck. |
| 046 | 4B | wavy, front | A | ~ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Smile, teeth, cheek creases, nose and jaw match the approved smile. Eyes are narrowed by the laugh. |
| 049 | 9B | wavy, front | B drop | ~ | ✗ | ~ | ✓ | ✓ | ~ | ✗ | ✗ | – | Broader, heavier nose, deep cheek folds, harsh oily skin. She looks about 35. |
| 050 | 4B | ponytail, left 3/4 | A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ~ | – | Eyes, nose, lips, chin and smile crease match the left three-quarter reference. Skin is slightly too smooth. Weakest of the A images. |
| 051 | 9B | wavy, front | B keep | – | ~ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Smile, cheek creases and jaw match. Eyes are lowered so eye shape isn't visible, the nose looks longer from this angle and the hair is lighter. |
| 052 | 9B | straight, front | B drop | ✓ | ~ | ~ | ~ | ~ | ~ | ✓ | ✓ | – | Longer, narrower face and a wider nose tip. The heavy pout hides her normal lip shape. Eye colour is right. |
| 053 | 4B | wet, front | B drop | – | ~ | ~ | ✓ | ✓ | ~ | ✗ | ✗ | – | Eyes are closed, skin is over-smoothed, the nose is rounder and she looks about 20. |
| 054 | 9B | wavy, front | B keep | ✓ | ~ | ✓ | ~ | ✓ | ✓ | ✓ | ✓ | – | Proportions fit her neutral face. Lips are fuller, the nose tip is shorter and rounder, and the overall look is more like a model. |
| 056 | 9B | wavy, left 3/4 | A | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ~ | ✓ | – | Nose, smile, creases, jaw and hair match closely. Slightly stronger eye lines, but still her. |
| 057 | 4B | bun, front | B drop | ~ | ~ | ~ | ✓ | ✓ | ~ | ✗ | ✗ | – | Airbrushed skin, rounder cheeks, broader nose and a softer jaw. She looks about 20. |
| 060 | 9B | wavy, left 3/4 | B keep | ✓ | ✓ | – | ✓ | ✓ | ✓ | ~ | ~ | – | Eyes, brow and nose fit, but the skin is harsh, she looks older and the scarf hides the jaw and chin. |

## Remaining balance

| | A only (10) | A + lean keep (19) |
|---|---|---|
| hair | wavy 7, straight 1, bun 1, ponytail 1 | wavy 12, ponytail 3, wet 2, straight 1, bun 1 |
| view | left 3/4 4, front 3, left profile 1, right profile 1, rear 1 | front 7, left 3/4 6, left profile 2, rear 2, right profile 1, right 3/4 1 |
| expr | neutral 4, soft smile 3, worried 1, not visible 1, laugh 1 | neutral 9, soft smile 5, not visible 2, laugh 2, worried 1 |
| framing | waist up 4, head and shoulders 4, knees up 2 | knees up 6, head and shoulders 6, waist up 5, full length 2 |
| light | soft indoor day 6, warm indoor 2, golden hour 1, backlight 1 | soft indoor day 8, warm indoor 4, overcast outdoors 3, sunny outdoors 2, golden hour 1, backlight 1 |
| clothes | casual 5, evening 3, swimwear 1, activewear 1 | casual 9, swimwear 4, activewear 3, evening 3 |

## Genuine gaps

1. Straight, ponytail, bun and wet hair from the front, with a neutral face.
2. Right three-quarter view: none in A, one in A + lean keep.
3. A smile with teeth that is not a laugh: none.
4. Night and flash light: none.
5. Full length with a clear face: none in A.
6. Sunny outdoor light and activewear with a clear face.

## Compared with V1

V1 (36 images) is the stronger identity dataset. In the same aligned view its 34 visible faces read as one woman far more consistently. V2 is ahead in hairstyles, clothing, swimwear, settings and the approved body. V2 is not ready to replace V1. V1 was reviewed as a group here, not graded image by image.
