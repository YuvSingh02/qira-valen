#!/usr/bin/env bash
# MP4 master (30 fps), 24 fps copy for Wan Animate 2, contact sheet, small preview; then private backup
set -euo pipefail
cd /workspace/sg; rm -rf out; mkdir out; C="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -pix_fmt yuv420p -movflags +faststart"
[ "$(ls frames/*.png | wc -l)" = 150 ]
V="scale=out_color_matrix=bt709:out_range=tv"
ffmpeg -y -loglevel error -framerate 30 -i frames/%04d.png -vf $V -c:v libx264 -crf 12 -preset slow $C out/sunglasses_reference_1080x1920_30fps.mp4
ffmpeg -y -loglevel error -framerate 30 -i frames/%04d.png -vf "fps=24,scale=720:1280:flags=lanczos:out_color_matrix=bt709:out_range=tv" -c:v libx264 -crf 12 -preset slow $C out/sunglasses_reference_720x1280_24fps_for_wan.mp4
for p in 1 2; do ffmpeg -y -loglevel error -framerate 30 -i frames/%04d.png -vf $V -c:v libx264 -b:v 3300k -preset slow -pass $p -passlogfile out/x $C out/preview.mp4; done; rm -f out/x*
ffmpeg -y -loglevel error -framerate 30 -i frames/%04d.png -vf "select='not(mod(n,10))',scale=300:-1,tile=8x2" -frames:v 1 -q:v 3 out/sheet.jpg
cp f.blend out/Qira_sunglasses_motion.blend; ls -l out; for f in out/*.mp4; do ffprobe -v error -show_entries stream=width,height,nb_frames,r_frame_rate,duration -of csv=p=0 $f; done; sha256sum out/preview.mp4
/venv/main/bin/python - <<'P'
import hashlib
from pathlib import Path
from huggingface_hub import HfApi
import os
a=HfApi(token=os.environ.get('HF_TOKEN'));r='yuvraj1205/qira-valen-private';assert a.repo_info(r).private;B='qira_v2/video/blender_sunglasses'
a.upload_folder(repo_id=r,folder_path='/workspace/sg/out',path_in_repo=B,commit_message='Blender motion reference: sunglasses')
i=a.repo_info(r,files_metadata=True);S={s.rfilename:s for s in i.siblings};bad=[]
P=[p for p in Path('/workspace/sg/out').iterdir()]
for p in P:
    s=S.get(f'{B}/{p.name}');d=p.read_bytes()
    if not s or (hashlib.sha256(d).hexdigest()!=s.lfs.sha256 if s.lfs else hashlib.sha1(b'blob %d\0'%len(d)+d).hexdigest()!=s.blob_id): bad.append(p.name)
print('BACKUP',len(P),'bad',bad,'private',i.private)
P
