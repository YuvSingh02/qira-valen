#!/usr/bin/env bash
# Final V2 set (36): freeze, then Mick's Dataset Tagger 1.5 (Krea 2 preset) through the real editor, same pinned node and model as V1. No training.
set -euo pipefail
SRC=/workspace/acfs; C=/workspace/acfs-env/ComfyUI; PY=$C/venv/bin/python; Q=/workspace/qira_v2; D=$Q/dataset/final_v2; K=$Q/captioning; IMG=$C/output/qira_v2_final36; LOG=/workspace/qira-logs
mkdir -p $K/evidence $LOG
[ -d $D ] || $PY - <<P
import json, shutil, hashlib, time
from pathlib import Path
from PIL import Image
S, O = Path("$Q/dataset/final_v2_candidates"), Path("$D"); h = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); C = json.load(open("configs/v2_dataset_final.json")); M = {r["id"]: r for r in json.loads((S / "manifest.json").read_text())["images"]}; T = O.with_name("final_v2_tmp"); (T / "images").mkdir(parents=True); R = []
for x in C["images"]: r = M[x["id"]]; f = T / "images" / f"{x['id']}.png"; shutil.copyfile(S / "images" / f.name, f); assert h(f) == r["sha256"]; R.append(r)
assert len(R) == 36; (T / "manifest.json").write_text(json.dumps(dict(status="approved 2026-12-26, frozen", trigger=C["trigger"], licence="contains FLUX.2 Klein 9B output: non-commercial, private", images=R, left_out=C["left_out"]), indent=1)); (T / "SHA256SUMS").write_text("".join(f"{r['sha256']}  images/{r['id']}.png\n" for r in R)); T.rename(O)
P
(cd $D && sha256sum -c --quiet SHA256SUMS && echo FROZEN $(ls images | wc -l))
$C/venv/bin/pip freeze 2>/dev/null | sort > $K/evidence/pip_before.txt
bash $SRC/scripts/setup/install_comfyui.sh --dir $C --phases 5 > $LOG/tagger_v2_install.log 2>&1 || { tail -15 $LOG/tagger_v2_install.log; exit 1; }
$C/venv/bin/pip freeze 2>/dev/null | sort > $K/evidence/pip_after.txt; echo "pip changes: $(diff $K/evidence/pip_before.txt $K/evidence/pip_after.txt | grep -c '^[<>]')"; grep -E "WARN|MISMATCH" $LOG/tagger_v2_install.log || true
$PY $SRC/scripts/setup/fetch_qwen3vl.py --report $K/evidence/vlm_verify.json 2>&1 | tail -1
[ ! -e $IMG ] || { echo "STOP: $IMG exists"; exit 1; }
mkdir -p $IMG; cp $D/images/*.png $IMG/; chmod 644 $IMG/*.png
W=$K/260713_MICKMUMPITZ_DATASET-TAGGER_1-5__qira_v2_final36.json; $PY scripts/captioning/build_tagger.py $W $IMG/
COMFY=$C PORT=8388 LOG=$LOG bash $SRC/scripts/setup/start_comfyui.sh
/workspace/pw-venv/bin/python $SRC/scripts/generation/run_ccc_original_ui.py --workflow $W --evidence $K/evidence/run1 --timeout-min 25 2>&1 | grep -v console | tail -5 | cut -c1-160
$PY - <<P
import hashlib, shutil
from pathlib import Path
I, K = Path("$IMG"), Path("$K"); t = sorted(I.glob("*.txt")); p = sorted(I.glob("*.png")); assert [x.stem for x in t] == [x.stem for x in p] and len(p) == 36, (len(t), len(p))
r = K / "captions_raw"; r.mkdir(); [shutil.copyfile(x, r / x.name) for x in t]; h = lambda x: hashlib.sha256(x.read_bytes()).hexdigest()
(K / "SHA256SUMS.captions_raw").write_text("".join(f"{h(x)}  {x.name}\n" for x in sorted(r.iterdir()))); (K / "raw_all.txt").write_text("\n".join(f"{x.stem}: {x.read_text().strip()}" for x in sorted(r.iterdir()))); print("CAPTIONS_OK", len(t))
P
(cd $D && sha256sum -c --quiet SHA256SUMS && echo FROZEN_INTACT)
