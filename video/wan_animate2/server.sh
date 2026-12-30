#!/usr/bin/env bash
# Wan Animate 2 ComfyUI on port 8402, own folders; text encoder and VAE are read from the existing files
set -euo pipefail
B=/workspace/wa2; cat > $B/paths.yaml <<Y
wa2:
  base_path: /
  diffusion_models: $B/models/diffusion_models
  clip_vision: $B/models/clip_vision
  text_encoders: /workspace/acfs-env/ai-toolkit/models/text_encoders
  vae: /workspace/acfs-env/ComfyUI/models/vae
  frame_interpolation: $B/models/frame_interpolation
Y
cd $B/ComfyUI; export PYTHONDONTWRITEBYTECODE=1
exec ../venv/bin/python main.py --listen 127.0.0.1 --port 8402 --disable-auto-launch --disable-all-custom-nodes --base-directory $B/base --extra-model-paths-config $B/paths.yaml --database-url sqlite:///$B/base/user/comfyui.db
