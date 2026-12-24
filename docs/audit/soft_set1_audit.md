# Soft-light set 1 (6 images)

Result: **3 PASS / 2 REVIEW / 1 REJECT**. Dataset total: 10 PASS (7 from batch 1 + 3).

Owner's QC rule for this set: minor clothing differences and a few natural freckles are not reasons to reject. Identity drift, artificial ageing and anatomy stay strict.

| Image | Seed | Verdict | Reason |
|---|---|---|---|
| EYES-CLOSED | 123456789 | PASS | C5's face and age, calm expression, white linen shirt. Light freckles and a few small spots |
| THREE-QUARTER | 1082606183813633 | PASS | Strong identity at a new angle, natural skin. The turtleneck came out sleeveless (minor) |
| QUIET-ANGER | 1082606183814290 | PASS | Strong identity and age, visible hand correct. The frown is stronger than the prompt asked for |
| QUIET-SADNESS | 1082606183814290 | REVIEW | Identity, age and expression good. Brown patch on the shaded cheek, more than freckles |
| SOFT-SMILE | 1082606183814290 | REVIEW | Hard sun despite "soft open shade": shiny cheek, eye lines, looks 30+ |
| LAUGHING | 123456788 | REJECT | Looks about 10 years older than C5; strong freckles and smile lines, broader arms. Hands are fine |

Verdicts are visual judgements against C5, not a face-recognition score.

Proof: 221 executed nodes; only STYLE (#547, emptied) and 7 prompt texts differ from batch 1. Reference close-up pixel-identical to the approved one (max difference 0). All 24 batch 1 images unchanged. No near-duplicate pairs within the set. 166 s.

Findings: the indoor soft-window images gave all 3 passes; both outdoor images came out sunny and older even though the prompts asked for shade. Light freckles recur in most images although C5 has few; if this continues the LoRA will probably learn them.
