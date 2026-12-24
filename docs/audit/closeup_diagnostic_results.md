# CLOSE-FRONT diagnostic: results of D1-D6 (2026-12-24)

**None is a PASS yet. The close-up prompt wording (D4) is the main cause of the rough skin.** My leading suspect, the face reference size (D1), was wrong for Qira.

Proof: for each test the job stored by the ComfyUI server was compared with the batch 1 job. Same 46 nodes; only the intended input differs; the changed value is a constant, not a link. For D1 the face reference really comes out at 512x512, in all others 1024x1024. Seed 2608003. Batch 1 image unchanged.

| Test | Cheek mottling L / R | Identity | Skin and age | Verdict |
|---|---|---|---|---|
| C5 master | 4.4 / 5.5 | - | - | target |
| Original | 10.1 / 10.3 | holds | freckles, lines, older | REVIEW |
| D1 face reference 512 | 8.9 / 9.0 | jaw narrower, smile weaker | small moles, lines; not younger | REJECT |
| D2 schedule 1248x832 | 9.6 / 8.6 | holds | about the same | REVIEW |
| D3 STYLE empty | 9.4 / 9.6 | holds very well, smile kept | slightly cleaner; still older | REVIEW |
| **D4 prompt wording** | **3.6 / 5.2** | same woman, but smile lost, face a little longer | clearly smoothest and youngest; light freckles, fine forehead lines | REVIEW (best skin) |
| D5 IdentityGuidance off | 11.5 / 12.3 | holds | worst freckles | REJECT |
| D6 consistency LoRA 0.60 | 9.2 / 9.6 | holds very well | slightly calmer; still older | REVIEW |

The mottling index is a rough guide: the master is softer, and D4 frames the face slightly smaller. Verdicts are by eye.

## Conclusions
1. "Extreme close-up" and "face visible in detail" drive most of the freckling. The test removed both, so their separate shares are unknown.
2. IdentityGuidance helps: turning it off made the skin worse. Keep it at 0.3.
3. Face reference size alone does not explain the clean F05 anchor. That difference must come from a combination, or from her face.
4. D3 and D6 keep her geometry and smile best, but clean the skin only a little.

## Proposed next step (not run)
One image: D4 wording + empty STYLE (D3). If it still is not a PASS: use Mick's own crop of the master face as the CLOSE-FRONT reference for the six dependants, so nothing is invented. That is a wiring change and needs its own approval.

## Follow-up: D4 wording + D3 empty STYLE, one image (2026-12-24, owner approved)
Server record: only `2772 string` and `547 string` differ from the batch 1 job; seed 2608003. Private HF `dataset/closeup_combo/`, `HF_OK 3`.

| | C5 master | D4 | Combination |
|---|---|---|---|
| Cheek mottling L / R | 4.4 / 5.5 | 3.6 / 5.2 | **3.5 / 4.2** |
| Face width / eye distance | 2.10 | 2.07 | 2.15 |
| Eye-to-chin / eye distance | 1.71 | 1.71 | 1.76 |
| Eye-to-mouth / eye distance | 1.03 | 1.09 | 1.10 |

Landmarks were read by eye, so the ratios are approximate; the mouth value also includes the lost smile.

**Verdict: usable as the reference close-up (conditional PASS).** Youngest and cleanest result; age fits the master. Open points: neutral instead of the master's slight smile (Mick's prompt asks for "neutral expression"), a few light spots remain, lips slightly fuller, no tank straps visible. No wiring changed; the six dependants were not rerun.
