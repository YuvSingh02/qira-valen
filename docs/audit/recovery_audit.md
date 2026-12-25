# Backup and recovery audit, 2026-12-26

**Verdict: safe to destroy Vast.ai instance 67897633.** No project file exists only there. Not destroyed; that is the owner's step.

## Method

1. Hashed 14,043 files on the instance and looked for the same content in Hugging Face and GitHub.
2. Backed up what was missing, then repeated the search.
3. Recovery drill: downloaded the whole private repo into an empty folder with an empty cache and hashed every file.

## Results

| Item | Result |
|---|---|
| Private repo, fresh download | 4,979 files, 8.76 GB, all match; repo private |
| V2 training set | 36 images + 36 captions, identical to the instance |
| V2 masters, body, hairstyle, face and profile references | 429 files, all match |
| V1 datasets and captions | 31 + 36 images, 36 captions, none missing |
| V1 checkpoints 250, 500, 750, 1000, 1250, 1500 | every LoRA and optimizer file downloaded, matched and opened |
| Checksum lists inside the backup | 1,244 entries match, 0 wrong. 108 more name files by a different folder; those files are covered by the full download check |
| 12 public model files used here | still online, same SHA-256, downloadable with the owner's login |
| Krea 2 Raw, Qwen-Image VAE (training) | pinned revisions online, downloadable |
| ComfyUI, 14 node packs, AI Toolkit | every pinned commit still downloadable |
| Both GitHub repos | fresh clones contain the current commits; Mick's original workflows pass their checksums |

## Found and fixed

- 835 files (651 unique, 711 MB) existed only on the instance: rejected face and hair attempts, ComfyUI inputs and previews, run plans, logs, a V2 checksum list. Now in private `final_backup/instance_67897633`. Nothing essential was among them.
- Two folders are called `training_v2`. The top-level `dataset/training_v2` is **V1**; the new set is `qira_v2/dataset/training_v2`. `docs/RECOVERY.md` says so, and the set's fingerprint is recorded there.

## What is left only on the instance

Python and its packages, the Vast.ai base image, download caches, temporary files, ComfyUI Manager's public lists. All are reinstalled or recreated. The exact package lists are saved.

## Limits

- The drill ran on this instance, not on a second GPU. Installation and training were not repeated; image setup last ran here on 2026-12-25, AI Toolkit on 2026-12-24 on instance 67773031.
- After the instance is gone, the private images exist only in one Hugging Face account. A second copy elsewhere is advised.
- Two models need the owner's accepted access on Hugging Face (Krea 2 Raw, Klein 9B). If a public model is withdrawn later, only its checksum is kept.
- The small face-distance script used for the identity figures was not kept; its results are in the reports.

Raw results: private `final_backup/recovery_audit_2026-12-26`. Scripts: `scripts/backup/recovery_audit.py`, `stage_only_here.py`, `recovery_test.py`.
