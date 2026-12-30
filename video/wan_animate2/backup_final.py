"""backup_final.py pre|post : private backup of the final render, every file hash compared. pre = inputs (while Wan is still working), post = results."""
import hashlib,shutil,sys
from pathlib import Path
from huggingface_hub import HfApi
a=HfApi();r='yuvraj1205/qira-valen-private';assert a.repo_info(r).private;W=Path('/workspace/wa2');G=Path('/workspace/sg');ph=sys.argv[1];U=W/f'upload_{ph}';B='qira_v2/video/wan_animate2_final'
if U.exists(): shutil.rmtree(U)
U.mkdir()
if ph=='pre':
    shutil.copytree(G/'frames_v4',U/'blender/frames_720x1280_30fps');shutil.copytree(G/'lay4',U/'blender/arm_layer')
    for p in (G/'f.blend',G/'out_v4/driver_30fps.mp4'): shutil.copy(p,U/'blender')
    (U/'start_photo').mkdir();[shutil.copy(W/'start'/n,U/'start_photo') for n in ('start_photo4.png','start_photo3.png','r2_e.png','r2_e.json')]
else:
    shutil.copytree(W/'base/output/final_seed830101',U/'raw_frames');shutil.copytree(W/'finf',U/'finished_frames');shutil.copytree(W/'review_final',U/'checks');(U/'video').mkdir();[shutil.copy(p,U/'video') for p in (W/'final').glob('final*.mp4')]
    (U/'logs').mkdir();[shutil.copy(p,U/'logs') for p in list(W.glob('*.log'))+[W/'sent/final_seed830101.json',W/'keys_final.json'] if p.exists()];shutil.copytree('/workspace/qira-valen/video/wan_animate2',U/'scripts',ignore=shutil.ignore_patterns('__pycache__'));shutil.copytree('/workspace/qira-valen/video/blender_sunglasses',U/'scripts_blender',ignore=shutil.ignore_patterns('__pycache__'))
P=[p for p in sorted(U.rglob('*')) if p.is_file()];a.upload_folder(repo_id=r,folder_path=U,path_in_repo=B,commit_message=f'Final sunglasses video ({ph})');i=a.repo_info(r,files_metadata=True);S={s.rfilename:s for s in i.siblings};bad=[]
for p in P:
    s=S.get(f'{B}/{p.relative_to(U)}');d=p.read_bytes()
    if not s or (hashlib.sha256(d).hexdigest()!=s.lfs.sha256 if s.lfs else hashlib.sha1(b'blob %d\0'%len(d)+d).hexdigest()!=s.blob_id): bad.append(p.name)
print('FINAL_BACKUP',ph,len(P),'files bad',bad,'private',i.private,flush=True)
if not bad: shutil.rmtree(U)
