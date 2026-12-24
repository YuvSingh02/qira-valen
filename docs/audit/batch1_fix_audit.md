# Six CLOSE-FRONT dependants, rerun with the new facial reference (2026-12-24)

**0 new PASS. 3 REVIEW, 3 REJECT.** (Before: 0 PASS, 2 REVIEW, 4 REJECT.) Batch 1 stays at 7 PASS of 24.

## Proof
- Exact batch 1 job reduced to 7 passes (221 nodes). Server record: only `2772 string` (approved D4 wording) and `2708 string_1` (empty STYLE for CLOSE-FRONT only) differ. The six kept their prompts, seeds, STYLE and wiring.
- The reference produced in this run is pixel-identical to the approved close-up (max difference 0).
- All 24 batch 1 images unchanged (sha256). Results are separate: private HF `dataset/batch1_fix/`, `HF_OK 20` at first upload.

## Strict QC against the C5 master
| Image | Before | After | Identity | Age and skin | Expression | Anatomy and clothing |
|---|---|---|---|---|---|---|
| CLOSE-PROFILE | REJECT | **REVIEW** | profile plausible | clearly cleaner; freckles and moles remain that C5 lacks | neutral, good | bare shoulders, no tank straps |
| BACKLIT | REVIEW | **REVIEW** | good, face slightly narrower | younger; blotchy cheeks in shadow | eyes closed, calm, good | ok |
| CLOSE-SMILE | REVIEW | **REVIEW** | good | slightly cleaner; hard sun still ages her | natural smile | teeth a little yellow |
| CLOSE-ANGRY | REJECT | **REJECT** | holds | almost unchanged: lines and freckles | strong | teeth ok |
| CLOSE-SAD | REJECT | **REJECT** | holds | dense freckles, aged | clear | bare shoulders |
| PARK-SMOKE | REJECT | **REJECT** | drifts older | slightly smoother, still about 10+ years too old | smile | leggings still malformed at the waist |

## Findings
1. The reference was a real but **minor** cause. My expectation in `batch1_audit.md` that fixing it would rescue these passes was too optimistic.
2. What is left comes from each pass itself: hard sun, rain, backlight, screaming, plus the shared STYLE phrase "natural human skin texture". F05 saw the same; there, soft-light versions of BACKLIT and CLOSE-SMILE passed (batch 2) while angry and sad failed again.
3. All 7 PASS images show the face at medium or small size, or from behind. No frontal close-up scene has passed for Qira yet.

## Proposed next step (not run)
A small targeted set with F05's soft-light prompts, "close-up" wording without detail phrases, and empty STYLE. Waist-up framing for angry and sad. Needs owner approval.
