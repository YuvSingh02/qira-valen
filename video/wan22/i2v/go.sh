#!/usr/bin/env bash
# fetch models, start the separate server, check the LoRAs really load, make the clips, stop the server
set -euo pipefail
cd /workspace/wan_i2v; H=/workspace/qira-valen/video/wan22/i2v
/venv/main/bin/python $H/fetch.py
curl -s -X POST -H 'Content-Type: application/json' -d '{"unload_models":true,"free_memory":true}' 127.0.0.1:8388/free || true
bash $H/server.sh > server.log 2>&1 & S=$!; trap "kill $S 2>/dev/null || true" EXIT
for i in $(seq 90); do curl -s -o /dev/null 127.0.0.1:8401/queue && break; sleep 1; done
/workspace/facev/bin/python $H/run.py
echo "lora keys not loaded: $(grep -c 'lora key not loaded' server.log || true)"; echo GO_DONE
