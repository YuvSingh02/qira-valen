# Rebuild Qira Valen on a fresh GPU

Nothing here depends on Vast.ai instance 67897633. Results of the drill: `docs/audit/recovery_audit.md`.

## Where everything is

| What | Where |
|---|---|
| V2 training set, 36 images + 36 captions | private HF `yuvraj1205/qira-valen-private`, **`qira_v2/dataset/training_v2`** |
| V2 frozen images, manifest, raw and corrected captions, tagger evidence | `qira_v2/dataset/final_v2`, `qira_v2/captioning` |
| V2 first 40, repairs, hair edits, candidates | `v2/dataset`, `qira_v2/dataset` |
| V2 masters, body, face, profile and hairstyle references | `v2/master_references`, `v2/body_references`, `v2/face_references_*`, `v2/hairstyle_references` |
| V1 LoRA and optimizer, steps 250 to 1500 | `training/Q1r4V4l3n_krea2_v1/step_NNNN` |
| V1 dataset, captions, master | `dataset/final_v2`, `dataset/training_v2`, `captioning`, `master` |
| Evaluations, Instagram set, logs, scrap images | `evaluation`, `instagram_collection_v1*`, `final_backup`, `instance-67773031-final` |
| Scripts, configs, reports | GitHub `YuvSingh02/Qira-Valen` |
| Installer, version pins, Mick's workflows, runners | GitHub `YuvSingh02/AI-Character-Film-Studio` at `d07146c` |
| Pose ControlNet, pose skeletons, 9D references | private HF `yuvraj1205/ai-character-film-studio-private` |

**Careful, similar names.** Everything under the top-level `dataset/` is **V1**: `dataset/final_v2` and `dataset/training_v2` are the second revision of the V1 set, also 36 pairs. The new V2 set is `qira_v2/dataset/training_v2`; its files are named `QV1-..` and `QV2-..`.

## You need (only the owner has these)

- GitHub login, and a Hugging Face login that can read both private repos. Log in on the new machine yourself: `hf auth login`, `gh auth login`.
- The same Hugging Face account must keep its accepted access to `krea/Krea-2-Raw` and `black-forest-labs/FLUX.2-klein-9b-fp8`.
- NVIDIA driver 580 or newer. 16 GB for images, **32 GB or more for training**.

## A. Image generation (16 GB)

```bash
git clone https://github.com/YuvSingh02/Qira-Valen.git /workspace/qira-valen && cd /workspace/qira-valen
bash scripts/setup/setup_qira_krea.sh          # QIRA_SETUP_OK: ComfyUI, Krea 2 Turbo, pins, checksums
bash scripts/setup/add_body_edit.sh            # Klein 9B (non-commercial)
bash scripts/setup/prep_ccc.sh                 # only for Mick's CCC 4.01
python scripts/phase9d/fetch_inputs.py         # V1 LoRAs 1000/1250/1500, master, pose files, style LoRA
```

Klein 4B: `/workspace/acfs/scripts/setup/download_models.py configs/models_klein4b.tsv --comfy /workspace/acfs-env/ComfyUI --report /tmp/k4.md`.
Tagger model: `/workspace/acfs/scripts/setup/fetch_qwen3vl.py --report /tmp/vlm.json`.

## B. Train the V2 LoRA (32 GB or more, only after the owner's approval)

```bash
git clone https://github.com/YuvSingh02/AI-Character-Film-Studio.git /workspace/acfs && git -C /workspace/acfs checkout d07146c
python3 -m venv /workspace/acfs-env/uv-venv && /workspace/acfs-env/uv-venv/bin/pip install -q uv huggingface_hub
bash /workspace/acfs/scripts/setup/install_ai_toolkit.sh                       # AI Toolkit 5686b55
/workspace/acfs-env/uv-venv/bin/python /workspace/acfs/scripts/setup/fetch_phase6_models.py --report /tmp/p6.json   # Krea 2 Raw, VAE
hf download yuvraj1205/qira-valen-private --include 'qira_v2/dataset/training_v2/*' 'qira_v2/dataset/training_v2.SHA256SUMS' --local-dir /workspace/hf
mkdir -p /workspace/qira-run/dataset && cp -r /workspace/hf/qira_v2/dataset/training_v2 /workspace/qira-run/dataset/training_final36
```

```bash
/workspace/acfs-env/uv-venv/bin/python /workspace/acfs/scripts/setup/fetch_qwen3vl.py --report /tmp/vlm.json   # text encoder for training
mkdir -p /workspace/qira-run/training
(cd /workspace/qira-run/dataset/training_final36 && sha256sum -c --quiet /workspace/hf/qira_v2/dataset/training_v2.SHA256SUMS && sha256sum * | LC_ALL=C sort -k2 | sha256sum)
# must print exactly ace0c213820ecdf8d5156a7defab397a5d84404ee3d298b1ae667c8f22fd0059
```

Node.js and npm must be on the machine (AI Toolkit's UI). Only if that fingerprint is exact, submit `configs/qira_v2_krea2_lora.yaml` with `scripts/training/aitk.py`, pause at 1,500 and back up with `scripts/training/backup_watch.py` (it was written for the V1 job name: check that first).

## C. Check the backup at any time

`scripts/backup/recovery_test.py` downloads everything into an empty folder and checks it. `scripts/backup/recovery_audit.py` lists anything that exists only on the current machine.
