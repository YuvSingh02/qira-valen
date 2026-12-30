#!/usr/bin/env bash
# rebuild the scene from the scripts and render it; own folder, own Python environment
set -euo pipefail
S=/workspace/sg; H=/workspace/qira-valen/video/blender_sunglasses; mkdir -p $S/r $S/frames $S/mh; cd $S; cp $H/*.py .
[ -d mh/mpfb2 ] || git clone -q --depth 1 https://github.com/makehumancommunity/mpfb2 mh/mpfb2
PY=$S/venv/bin/python; [ -x $PY ] || { "$(readlink -f /workspace/acfs-env/ComfyUI/venv/bin/python)" -m venv $S/venv; $PY -m pip install -q bpy==5.3.1 scipy numpy pillow; }
export HOME=$S/home; mkdir -p $HOME
$PY a_base.py; $PY b_char.py; $PY c_build.py; $PY e_rig.py; $PY f_anim.py; echo BUILD_OK
$PY render.py ${1:-128} ${2:-1-150}
