#!/usr/bin/env bash
# F05 Phase 5 method for Qira: freeze V2, pinned tagger nodes, verified Qwen3-VL-4B, Mick's tagger through the real editor. No training.
set -euo pipefail
SRC=/workspace/acfs; C=/workspace/acfs-env/ComfyUI; PY=$C/venv/bin/python; LOG=/workspace/qira-logs; D=/workspace/qira-run/dataset; K=/workspace/qira-run/captioning; IMG=$C/output/qira_final_v2
mkdir -p $K/evidence
[ -d $D/final_v2 ] || $PY scripts/validation/freeze_dataset.py configs/dataset_final_v2.json | cut -c1-60
cmp configs/final_v2.sha256 $D/final_v2/SHA256SUMS; echo "V2 frozen, checksums match GitHub"
bash $SRC/scripts/setup/install_comfyui.sh --dir $C --phases 5 > $LOG/tagger_install.log 2>&1 || { tail -15 $LOG/tagger_install.log; exit 1; }
grep -cE "^ok" $LOG/tagger_install.log; grep -E "WARN|MISMATCH" $LOG/tagger_install.log || true
$PY $SRC/scripts/setup/fetch_qwen3vl.py --report $K/evidence/vlm_verify.json 2>&1 | tail -1
[ ! -e $IMG ] || { echo "STOP: $IMG exists"; exit 1; }
mkdir -p $IMG; cp $D/final_v2/images/*.png $IMG/; chmod 644 $IMG/*.png
W=$K/260713_MICKMUMPITZ_DATASET-TAGGER_1-5__qira_v2_krea2.json; $PY scripts/captioning/build_tagger.py $W $IMG/
COMFY=$C PORT=8388 LOG=$LOG bash $SRC/scripts/setup/start_comfyui.sh
tr '\0' '\n' < /proc/$(pgrep -f "main.py --listen 127.0.0.1 --port 8388" | head -1)/environ | grep -E "^(USE_HUB_KERNELS|HF_HUB_OFFLINE)="
/workspace/pw-venv/bin/python $SRC/scripts/validation/editor_prompt_check.py --workflow $W --out $K/evidence/editor_check | tail -1
/workspace/pw-venv/bin/python $SRC/scripts/generation/run_ccc_original_ui.py --workflow $W --evidence $K/evidence/run1 --timeout-min 20 2>&1 | grep -v console | tail -6 | cut -c1-200
$PY - <<P
import hashlib, json, shutil
from pathlib import Path
I, K = Path("$IMG"), Path("$K"); t = sorted(I.glob("*.txt")); p = sorted(I.glob("*.png")); assert [x.stem for x in t] == [x.stem for x in p] and len(p) == 36, (len(t), len(p))
r = K / "captions_raw"; r.mkdir()
for x in t: shutil.copyfile(x, r / x.name)
h = lambda x: hashlib.sha256(x.read_bytes()).hexdigest(); (K / "SHA256SUMS.captions_raw").write_text("".join(f"{h(x)}  {x.name}\n" for x in sorted(r.iterdir())))
j = json.loads((K / "evidence/run1/prompt_sent_by_editor.json").read_text())["prompt"]; s = json.dumps(j)
print("sent job:", [v["inputs"].get("model_selection") or v["inputs"].get("model_name") or v["inputs"].get("model") for v in j.values() if v["class_type"] in ("CCC_PromptStudio", "AILab_QwenVL")], "trigger in job", "Q1r4V4l3n" in s)
(K / "raw_all.txt").write_text("\n".join(f"{x.stem}: {x.read_text().strip()}" for x in sorted(r.iterdir()))); print("CAPTIONS_OK", len(t))
P
(cd $D/final_v2 && sha256sum -c --quiet SHA256SUMS && echo V2_INTACT)
