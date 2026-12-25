#!/usr/bin/env bash
# Phase 9D recreation with Qira: exactly 39 images, once each, no retries. Needs setup_qira_krea.sh (QIRA_SETUP_OK) and fetch_inputs.py (P9DQ_FETCH_OK).
# No training, video or upscaling files. The DWPose extractor is not installed: the approved F05 skeletons are reused.
set -euo pipefail
R=/workspace/qira-valen; W=/workspace/p9dq; I=$W/inputs; A=/workspace/acfs; C=/workspace/acfs-env/ComfyUI; PY=$C/venv/bin/python; PW=/workspace/pw-venv/bin/python; L=$W/logs; mkdir -p "$L" "$W/run"; cd "$R"
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$L/run.log"; }
[ ! -s "$W/run/results.jsonl" ] || { say "STOP: this run already has results"; exit 1; }
N=$C/custom_nodes/comfyui-krea2-ostris-edit; PIN=7756566160c4a1b24bb1bd9f0ff3ced1a83d7547
[ -d "$N" ] || git clone -q https://github.com/ostris/comfyui-krea2-ostris-edit.git "$N"; git -C "$N" -c advice.detachedHead=false checkout -q $PIN; [ "$(git -C "$N" rev-parse HEAD)" = $PIN ]; say "pose node pinned"
cp -r "$I/loras/." "$C/models/loras/"; mkdir -p "$C/input/acfs"; cp "$I"/skeletons/*.png "$C/input/acfs/"
(cd "$I/loras" && find . -name '*.safetensors' -exec sha256sum {} +) | (cd "$C/models/loras" && sha256sum -c -) | tee "$L/loras_check.txt"; (cd "$C/models" && sha256sum -c "$R/configs/models_krea.sha256") | tee "$L/models_check.txt"
"$PY" scripts/phase9d/prep.py build "$A" "$I/krea2_controlnet_pose.json" "$W/wf" | tee -a "$L/run.log"
COMFY=$C PORT=8388 LOG=$L bash "$A/scripts/setup/start_comfyui.sh"; CL=$(ls -t "$L"/comfy_start_*.log | head -1)
curl -s 127.0.0.1:8388/object_info | "$PY" -c "import json,sys;d=json.load(sys.stdin);m=[k for k in ('Krea2OstrisEditModelPatch','TextEncodeKrea2OstrisEdit','FluxKontextMultiReferenceLatentMethod','AutoCropFaces','ImageAddNoise') if k not in d];n=[x for x in d['LoraLoaderModelOnly']['input']['required']['lora_name'][0]];print('missing nodes',m,'| loras',n);sys.exit(bool(m))" | tee -a "$L/run.log"
# Same editor preflight as F05's run_phase9d.sh (queues nothing). On a new install it also takes ComfyUI's one-time welcome pop-up, which otherwise covers the Run button.
"$PW" "$A/scripts/validation/editor_prompt_check.py" --workflow "$W/wf/qira/P9DQ_01_c1000_s94001.json" --out "$L/preflight_text" | tail -1 | tee -a "$L/run.log" | grep -q EDITOR_PROMPT_OK || { say "STOP: editor text"; exit 1; }
"$PW" "$A/scripts/validation/editor_prompt_check.py" --workflow "$W/wf/qira/P9DQ_03_c1000_s94003.json" --out "$L/preflight_pose" | tail -1 | tee -a "$L/run.log" || true   # known note: skeleton path not in the combo list
"$PY" - "$L/preflight_pose/editor_prompt_check.json" <<'P'
import json, sys
p = json.load(open(sys.argv[1]))["problems"]; assert all(x[0] == "102" and "not in combo" in x[2] for x in p), p; print("EDITOR_POSE_OK")
P
nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu --format=csv,noheader,nounits -l 2 > "$L/vram.csv" & G=$!; trap 'kill $G 2>/dev/null || true' EXIT
say "generation start"; "$PW" "$A/scripts/eval/run_ui_batch.py" --plan "$W/wf/plan.json" --evidence "$W/run" | tee -a "$L/run.log"; say "generation end"
grep -iE "lora|patches|Requested to load|loaded (completely|partially)" "$CL" | sort | uniq -c > "$L/lora_log_lines.txt" || true
K=$(grep -c "lora key not loaded" "$CL" || true); M=$(grep -ci "out of memory" "$CL" || true); say "lora key not loaded: $K | OOM: $M | peak VRAM MiB: $(awk -F', ' '$2+0>m{m=$2+0}END{print m}' "$L/vram.csv")"; [ "$K" = 0 ] || { say "STOP: unloaded LoRA keys"; exit 1; }
"$PY" scripts/phase9d/post.py proof | tee -a "$L/run.log"; "$PY" scripts/phase9d/post.py sheets | tee -a "$L/run.log"; [ "$(ls "$W/result/images" | wc -l)" = 39 ]; say P9DQ_ALL_OK
