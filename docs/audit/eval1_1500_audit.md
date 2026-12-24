# Checkpoint evaluation 1 (750, 1000, 1250, 1500)

144 images: 18 prompts x seeds 101 and 202 x 4 checkpoints. Mick's original Krea 2 workflow (working copies, only prompt, seed, model file, LoRA name and output name changed), Krea 2 Turbo, LoRA 0.96, no other LoRA, 1920x1080. Sent jobs prove the right checkpoint and seed for all 144; 0 failures. Prompts: `configs/eval_prompts_v1.json`. Images and 36 numbered sheets: private HF `evaluation/eval1/`.

**Scores are one reviewer's visual judgement (Claude), not a face-recognition measurement.** Two seeds per prompt is a small sample.

| Checkpoint | Identity | Realism | Overall usability | Main reason |
|---|---|---|---|---|
| 750 | 7.0 | 7.5 | 6.5 | Brown eyes and tied-back hair in some images, added hoop earrings, masculine face in winter clothes |
| 1000 | 7.5 | 7.0 | 6.5 | Flattest, greyest skin and strongest ageing; masculine winter face at seed 101 |
| 1250 | 8.0 | 7.0 | 7.0 | Stable identity; weak surprise, aged fear and sadness |
| **1500** | **8.5** | **7.5** | **7.5** | Closest to C5, steadiest eyes and hair, winter face stays feminine |

## Findings
- **Age (main fault, all checkpoints):** neutral, sad, angry and fearful close-ups look about 35-40, not 25. Laughter, cafe smile, high angle, gown and suit are closer to C5. The training images look younger, so this appears at generation time; cause not proven.
- **Leak without the trigger (all checkpoints):** "a woman in a red coat" is Qira; the blonde woman has Qira's face with blonde hair.
- **Trigger only** ("a photograph of Q1r4V4l3n") gives a sign with the word on it, 8 of 8. Identity is tied more to "woman" than to the trigger.
- **Expressions:** laughter, sadness, fear and anger read clearly at all checkpoints (anger is more of a scowl); surprise is weak at 1250. Surprise and fear were not in the dataset.
- **Angles:** low and high angle good. "Side profile" gives three-quarter or near-profile views, never a true profile.
- **Body:** natural anatomy in full-body shots, but hips look slimmer than C5; loose clothes limit the comparison.
- **Clothing:** suit, gown, trench coat, winter wear and gym wear all follow the prompt.
- **Artefact:** gym seed 202 has an extra hand holding a foam roller at all four checkpoints. "Holding a plank" is probably misread; reword it.
- **Memorisation:** no copied scene, outfit or background found. The nearest matches (surprise/image 16, low angle/image 01) share only the centred pose.
