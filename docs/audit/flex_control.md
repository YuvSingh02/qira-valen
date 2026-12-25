# Control without the Qira LoRA (2026-12-25)

12 images, one attempt each, same seeds as `flex_test.md`: 6 with the same prompt minus the trigger, 6 with short prompts (49-53 words). Qira LoRA bypassed; Elusarca 0.60 and all other settings unchanged. **Gate: owner review.**

Expression / hairstyle, 0-10, one reviewer's visual judgement (Claude), one seed. Identity not judged.

| Scenario | LoRA 0.80 | LoRA 0.96 | No LoRA, same prompt | No LoRA, short prompt |
|---|---|---|---|---|
| 01_beach_wink | 6 / 8 | 3 / 7 | 6 / 9 | 8 / 9 |
| 02_soho_smirk | 2 / 5 | 4 / 4 | 4 / 9 | 3 / 10 |
| 03_restaurant_surprise | 1 / 8 | 1 / 8 | 1 / 9 | 9 / 9 |
| 04_morning_shy | 2 / 8 | 2 / 5 | 2 / 9 | 8 / 9 |
| 05_pilates_talk | 8 / 9 | 7 / 9 | 8 / 9 | 9 / 9 |
| 06_club_eyeroll | 2 / 4 | 2 / 3 | 2 / 7 | 2 / 9 |
| **Mean** | **3.5 / 7.0** | **3.2 / 6.0** | **3.8 / 8.7** | **6.5 / 9.2** |
| **Both at least 7** | 1 of 6 | 1 of 6 | 1 of 6 | 4 of 6 |

## Reading
- **Expression: the long prompts are the main problem, not the LoRA.** Same prompt without the LoRA: 3.8 against 3.5 and 3.2 with it. Short prompt without the LoRA: 6.5. Surprise went from 1 to 9 and the shy look from 2 to 8.
- **Hairstyle: the LoRA is the main problem.** Same prompt: 8.7 without it, 7.0 and 6.0 with it. Waves and bangs come from the LoRA; the base model makes straight, sleek and fringe-free hair.
- **Smirk with a raised eyebrow, and the eye roll, fail in all four variations.** The cause is not isolated: base model, 8 steps, CFG 1, Elusarca or wording.
- **This corrects `flex_test.md`:** missing expressions in the dataset were named there as a likely cause. The base model fails the same long prompts, so that is not needed to explain most of the failures.

## Limits
- One seed per scenario. The short prompts also use plainer words ("shocked", "winking") and other compositions, so length and wording are not separated.
- **Short prompts with the Qira LoRA were not tested.** The LoRA may still weaken expressions there.
- Short-prompt side effects: a phone in her hand in 05, a toothy smile instead of closed lips in 04, garbled street sign and more background blur in 02.

## Run
Proof: Qira LoRA node and trigger absent from all 12 sent jobs; the rest of the graph equals the flexibility test apart from prompt, seed and name. 0 unloaded keys, 0 out-of-memory errors, 150 s of generation (about USD 0.01). Prompts: `configs/flex_control.json`. Backup: private HF `evaluation/flex_control/`, 63 files verified, 0 bad. Checksums: `configs/flex_control_images.sha256`.
