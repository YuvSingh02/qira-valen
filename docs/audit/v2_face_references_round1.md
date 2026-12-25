# V2 facial references, round 1 (2026-12-25)
Status: **waiting for the owner. No pilot, no training.** 15 of 15 generations used, 3 per reference, none hidden.
Input: approved V2 front master only (sha f85f5e7d...), as a head crop (round 1) or head plus face crop (rounds 2 and 3). Klein 4B, 4 steps, 1024 x 1280, full redraw. No V1 image, no Candidate 2, no mirroring, no pasted pixels. Script: `scripts/v2/face_refs.py`.

| Reference | Best | Verdict (one reviewer's visual judgement) |
|---|---|---|
| Open smile | 2 | Usable. Good likeness and teeth; lines beside the eyes read a little older |
| Left three-quarter | 2 | Usable with reservations. Correct angle; faint forehead lines and freckles |
| Right three-quarter | 2 | Best of all. Candidate 1 faced the wrong way: reject |
| Left profile | 1 | Provisional. Close to 90 degrees, youngest look; small moles. Candidate 2 is the truest profile but has bumpy skin and a stronger nose |
| Right profile | none | Not a true profile: trace of the far brow or lashes in all three. Candidate 2 is closest |

Shared problems: faces read about 28 to 32, not 25; the master's head is only about 200 px wide, so fine detail is invented; hair slightly darker; bangs fuller in the profiles; the nose differs between left and right profile.
Private store: `v2/face_references_round1`.
