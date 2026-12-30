#!/usr/bin/env bash
# Second ComfyUI for WAN on port 8399. Same program as the Krea server, but own output, user and temp folders; model folders are only read.
set -euo pipefail
W=/workspace/wan_eval; mkdir -p $W/out $W/user $W/temp $W/input
cat > $W/paths.yaml <<Y
wan:
  base_path: /
  diffusion_models: /workspace/acfs-env/ai-toolkit/models/diffusion_models
  text_encoders: /workspace/acfs-env/ai-toolkit/models/text_encoders
  loras: /workspace/qira-wan/output/qira_v2_wan22_pilot01
Y
cd /workspace/acfs-env/ComfyUI; export PYTHONDONTWRITEBYTECODE=1
exec venv/bin/python main.py --listen 127.0.0.1 --port 8399 --disable-auto-launch --disable-all-custom-nodes --extra-model-paths-config $W/paths.yaml --output-directory $W/out --user-directory $W/user --temp-directory $W/temp --input-directory $W/input --database-url sqlite:///$W/user/comfyui.db
