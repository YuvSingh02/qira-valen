# Final dataset v1: 31 images, frozen

Status: **waiting for the owner's approval. No captioning or training is authorised.**
Images: private Hugging Face `dataset/final_v1`. List: `configs/dataset_status.json`. Checksums: `configs/final_v1.sha256` (file sha256 `d51f86671a37f3b97523bcbfdbe3ace5132814461b225cec304cbb48b03031cb`).
Verdicts are visual judgements against C5, not a face-recognition score.

## Final batch (soft set 4, 16 images): 10 kept, 5 held, 1 rejected

| Image | Seed | Verdict | Reason |
|---|---|---|---|
| A1-LEFT-PROFILE | 2026122601 | HELD | Several spots and harsh light; A2 shows the same angle with cleaner skin |
| A2-RIVER-PROFILE | 2026122602 | KEPT | Clean left profile; faint brown tone on the cheek |
| A3-LOOK-BACK | 2026122603 | KEPT | New angle, strong likeness; about five small moles on the cheek |
| A4-PATH-AWAY | 2026122604 | KEPT | New rear angle; face too small to train the likeness |
| A5-LOOK-UP | 2026122605 | KEPT | New raised-chin angle, natural skin |
| A6-WINDOW-READ | 2026122606 | KEPT | Seated side view, hands correct |
| B1-RUG-SEATED | 2026122607 | KEPT | Seated, good likeness; red nail polish added |
| B2-STEPS-SEATED | 2026122608 | HELD | Rough skin, looks older |
| B3-TERRACE-SEATED | 2026122609 | KEPT | Strong likeness; small unexplained skin-coloured shape beside her hand |
| B4-STAIRS | 2026122610 | HELD | Looks older, nose shape differs |
| B5-PARK-WALK | 2026122611 | REJECT | Three hands |
| B6-JOGGING | 2026122612 | HELD | Real-looking sports brand logo; heavier jaw |
| C1-YOGA-LUNGE | 2026122613 | KEPT | Movement and body shape correct; small face |
| C2-COOKING | 2026122614 | KEPT | Good likeness, hands correct |
| C3-BRIDGE-LEAN | 2026122615 | KEPT | Strong likeness, natural smile |
| C4-HIKING | 2026122616 | HELD | Blotchy face, hair looks shorter |

Proof: 3 jobs; only STYLE, prompt texts and own seeds changed; reference identical (max difference 0); 74 earlier images unchanged; 451 s.

## Removed from the earlier 23

- HIGH-ANGLE: exaggerated surprised expression, against the owner's rule.
- F2-FRONT-SMILE: same head position and framing as F1 (hash distance 3 of 64).

All other earlier REVIEW and REJECT verdicts stand. Nothing was deleted; left-out images stay in their batch folders.

## Duplicates in the final 31

0 exact. Closest pairs: 6 of 64 (I03 / F1), 7 (T-POSE / BACK-VIEW, EYES-CLOSED / F1). By eye EYES-CLOSED and F1 share framing but differ in eyes, clothes and background; kept.

## Diversity

| Aspect | Count |
|---|---|
| Outfit | 6 master outfit (19%), 25 different single outfits |
| Framing | 8 close-up, 9 waist-up or medium, 14 knees-up or full-body |
| View | 9 frontal, 14 turned, 5 profile, 3 from behind |
| Setting | 5 plain wall, 16 indoor rooms, 10 outdoors |

## Known limits

- Light freckles appear in more images than in C5; the LoRA may learn them.
- C5 has no side view, so the nose shape in the profiles is the model's own and cannot be checked.
- No laughing image and no swimwear or evening wear; only 2 open smiles.
- Hair looks shorter in A4 and the yoga image.
- Licence question Q-R1 (FLUX.2 Klein 9B is non-commercial) is still open; keep private.
