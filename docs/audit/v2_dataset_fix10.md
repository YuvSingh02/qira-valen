# Qira V2 dataset: ten corrections (2026-12-26)
Status: **nine corrected, 047 open. Waiting for the owner.** No training, no further dataset images.

The other 30 images are byte-identical to the first selection (sha256 checked). `accepted40` stays as it was; the corrected set is `accepted40_v2`. 018 is unchanged and relabelled from surprised to worried.

| Row | Result | Made with | Attempts | Identity | Body | Realism | Anatomy | Remaining remarks |
|---|---|---|---|---|---|---|---|---|
| 003 | corrected, head to toe | 9B body, 4B head | 4 | good | good | good | good | attempt 3 used; attempt 4 failed. Two small fabric spots evened out by pixel repair, no model |
| 008 | corrected, head to toe | 9B body, 4B head | 2 | very good | good | good | good | - |
| 011 | corrected | 4B | 4 | good | good, sits sideways | flash look | good | phone under her hand was not asked for; skin rather pale |
| 015 | corrected | 9B | 1 | good | good | good | both arms complete | mirror plausible; dark straps in the reflection differ slightly |
| 019 | corrected | 9B | 2 | good | - | good | good | - |
| 035 | corrected, head to toe | 9B body, 4B head | 4 | good | good | good | good | - |
| 036 | corrected | 4B | 4 | moderate to good | good | good | good | eyes look brown in the dark |
| 047 | **open** | 4B best try | 4 | not convincing | - | good | good | light and age better; original kept in place |
| 053 | corrected | 4B | 3 | good | - | good | good | head lies back instead of on the cheek |
| 057 | corrected | 4B | 3 | good | - | good | good | skin has more texture, still fairly even |

Scores are visual judgements by the assistant.

**What worked:** pictures anchored on the approved hairstyle picture ("keep the woman in the first image exactly"); 4B for bare-forehead faces, where 9B repeatedly looked older; head drawn anew at higher resolution on a good full-length 9B body. That head method only works when she faces the camera almost as in the reference: in three-quarter views it gave double ears (011, 036, 047 versions rejected).

**Time and cost, RTX 5070 Ti at USD 0.227/h:** 31 attempts (17 with 9B, 14 with 4B), 24.5 min generation, about USD 0.09; 27.2 min from first start to last image, about USD 0.10. Not included: about 6 min lost before that by a fault in the queue script, review time after it, bandwidth.

Provenance: `fix10/provenance.jsonl` (all attempts, including rejected ones) and `accepted40_v2/manifest.json` (model, workflow, seed, prompt, inputs, base image, licence, replaced file). Images with a 9B body keep the 9B licence limits.
