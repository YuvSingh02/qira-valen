#!/usr/bin/env bash
# processor work only, before the clock starts: recorded turn (CMU 69_17, free for research and commercial use), outfit, both movements
set -e; cd /workspace/sg; export HOME=/workspace/sg/home; G=/workspace/qira-valen/video/grwm_reel; cp $G/{w_dress,w_anim,w_set,bvh}.py /workspace/qira-valen/video/blender_sunglasses/render_time.py .; mkdir -p cmu ../wa2/grwm/start ../wa2/grwm/review
[ -s cmu/69_17.bvh ] || curl -sfL -o cmu/69_17.bvh https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/069/69_17.bvh; sha256sum cmu/69_17.bvh; export BVH=/workspace/sg/cmu/69_17.bvh
./venv/bin/python w_dress.py | grep _OK; ./venv/bin/python w_anim.py sway w_sway.blend | grep -E "foot|_OK"; ./venv/bin/python w_anim.py turn w_turn.blend | grep -E "foot|steps|_OK"; echo PREPARED
