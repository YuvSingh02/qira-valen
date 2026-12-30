#!/usr/bin/env bash
# Image-to-video ComfyUI, port 8401, own base folder. Same program version as the tested setup (v0.28.2, 306af3a).
set -euo pipefail
B=/workspace/wan_i2v/base; cat > /workspace/wan_i2v/paths.yaml <<Y
wan:
  base_path: /
  diffusion_models: /workspace/wan_i2v/models/diffusion_models
  loras: /workspace/wan_i2v/models/loras
  text_encoders: /workspace/acfs-env/ai-toolkit/models/text_encoders
  vae: /workspace/acfs-env/ComfyUI/models/vae
Y
mkdir -p /workspace/wan_i2v/models/diffusion_models /workspace/wan_i2v/models/loras; cd /workspace/acfs-env/ComfyUI
# pydeps comes last on the path, so the Krea environment's own packages always win
export PYTHONDONTWRITEBYTECODE=1; SITE=/workspace/wan_i2v/site; mkdir -p $SITE; echo "import sys; sys.path.append('/workspace/wan_i2v/pydeps')" > $SITE/sitecustomize.py; export PYTHONPATH=$SITE
exec venv/bin/python main.py --listen 127.0.0.1 --port 8401 --disable-auto-launch --base-directory $B --extra-model-paths-config /workspace/wan_i2v/paths.yaml --database-url sqlite:///$B/user/comfyui.db
