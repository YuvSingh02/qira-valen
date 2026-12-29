# V1 vs V2: blind evaluation, 88 images (2026-12-29)

**V2 is the better working LoRA when the prompt names "a 25-year-old woman" and her hairstyle. V1 still carries her identity better when hair is not named.** V1 stays as backup. No training was done.

## Proof of a fair test

- Both LoRAs: SHA-256 as recorded, 512 tensors, 256 patches attached in the CPU check and in all 88 log entries, 0 keys not loaded. Overall strength of the change: V1 21.4, V2 20.0.
- 44 pairs. The 88 jobs the editor really sent are identical within each pair except for the LoRA file: prompt, seed, strength, sampler, size.
- 88 of 88 images made once, none left out or repeated. Before the run, one start failed on ComfyUI's welcome window; no image had been made.
- Prompt list refined within the approved 88 to cover all five hairstyles with and without bangs and the trigger pair.
- Scores were committed (`a91d8d5`) before the A/B key was opened. One reviewer (Claude). Limit: V1's habit of showing curtain bangs can be recognised, so the blinding is not perfect.

## Results

| Category | Blind result | Measured |
|---|---|---|
| Trigger alone (2 pairs) | **both fail: a man in all 4 images** | - |
| Trigger + "25-year-old woman" (2) | both give a woman; V1 closer in both (V2 ties or sleeks her hair) | V1 closer in both |
| Hair as asked (14) | **V2 14 of 14; V1 4 full, 3 partial, 7 failed** | - |
| Face, hair prompts (14) | V2 3, V1 0, equal 11 | 0.434 V2, 0.423 V1; tied-up hair 0.429 V2, 0.468 V1 |
| Signature hair named (8) | V2 5, V1 0, equal 3 | 0.432 V2, 0.414 V1 |
| Expressions and angles (8) | laugh equal, worried V2, three-quarter V1, profile equal | not reliable for turned faces |
| Body shape (12) | **V2 11, equal 1** | front waist to hip: V2 0.71, V1 0.74, master about 0.68 |
| Face in body shots, hair not named (6 front) | V1 6 | V1 closer in all 6: 0.425 against 0.488 |
| Clothing (44) | both follow it; small invented logos on sportswear in both; V1 chose two-colour swimsuits when no colour was named | - |
| Realism, skin | equal: natural pores, freckles and fine hair, light grain | - |
| Leak on others (3) | V2 less in all 3, but both leak | "any woman" 0.336 V1, 0.428 V2 |

Measured = distance to the approved C5 master, dlib, lower is closer. The two approved masters are 0.11 apart, so differences of 0.02 mean little. Using the V2 master gives the same order. Side and rear faces are left out. Automatic body widths failed and were discarded; the ratios are hand-read from three images each, about 3% uncertain.

## Findings

1. **Hair is solved.** V1 answers most requests with curtain bangs. V2 gives straight, ponytail, bun, wet and wavy, with or without bangs, and keeps the same face to the same degree (mean distance between hairstyles 0.374 V2, 0.371 V1).
2. **Body is better, not finished.** V2 has a clearer waist and hips and more bust in side view, with no body words. From the front the bust is still smaller than the approved master.
3. **Identity depends on the words.** V2 needs the hairstyle in the prompt. Without it she may get tied, sleek or parted hair and looks less like Qira.
4. **Correction to the training log:** a man from the trigger alone is not a V2 fault. V1 does the same at 0.80 on these prompts. Always write "a 25-year-old woman".
5. Both look older than 25 when worried in dim light, V1 more so (about 40).
6. "A woman in a purple coat" without the trigger still looks like Qira with both. Keep the LoRA off for other people.
7. Royal blue did not appear unasked.

## Against the rule fixed in advance

Hair: V2 wins. Body: V2 wins. Identity with signature hair not worse: **borderline** (better by eye, slightly worse measured, within the noise). Recommendation: use V2, keep V1 for backup. No sign that more steps are needed first.

## Prompt recipe for V2

`Q1r4V4l3n, a 25-year-old woman, long wavy hair with curtain bangs, ...` Strength 0.80; 0.96 measured slightly worse likeness for V2 in both prompts where the face is visible (V1 gained instead).

Images, sheets, key, sent jobs, measurements: private `evaluation/v1_vs_v2`.
