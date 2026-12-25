# Age and strength test at checkpoint 1500 (24 images)

Strengths 0.80, 0.90, 0.96 x seeds 101 and 202 x 4 prompts. "a 25-year-old woman" replaces "a woman" in the three Qira prompts; the blonde control prompt is unchanged. Sent jobs prove strength, seed, prompt and LoRA for all 24, and every other setting is identical to evaluation 1. No other LoRA added. Private backup pending; the files are on the GPU box in `/workspace/qira-run/eval2`.

Scores are one reviewer's visual judgement (Claude), two seeds per prompt.

| Setting | Identity | Apparent age | Skin texture | Expression | Realism |
|---|---|---|---|---|---|
| Previous, 0.96, no age wording | 8.5 | 5.5 (about 35-40) | 6.5 | 7.5 | 7.5 |
| 0.96 + age wording | 8.5 | 6.5 (about 30-34) | 7.0 | 7.5 | 7.5 |
| 0.90 + age wording | 8.5 | 7.0 (about 29-33) | 7.0 | 7.5 | 7.5 |
| **0.80 + age wording** | **8.5** | **7.5 (about 28-32)** | **7.5** | **7.5** | **8.0** |

- **Age wording helps** at the same strength and seeds: weaker mouth lines and softer under-eyes, clearest at seed 202. She still looks older than 25.
- **0.80 is best.** Skin is smoother with natural freckles, and the likeness does not visibly drop. The gain over 0.90 is small. It is the lowest strength tested, so the true best could be lower.
- **Sadness improves least.** At seed 101 the 0.96 image is as good as or better than 0.80, partly because the head pose changed.
- **Leak is not fixed.** The blonde control still has Qira's face at all three strengths.
- The 0.96 control images match evaluation 1 exactly, but took 2 s each, so ComfyUI most likely reused cached results. This is not an independent repeat.
