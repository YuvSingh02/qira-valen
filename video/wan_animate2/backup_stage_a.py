"""backup_stage_a.py : private backup of the 10-second Stage A, every file hash compared."""
import hashlib,shutil
from pathlib import Path
from huggingface_hub import HfApi
a=HfApi();r='yuvraj1205/qira-valen-private';assert a.repo_info(r).private;W=Path('/workspace/wa2');G=Path('/workspace/sg');U=W/'upload_stage_a';B='qira_v2/video/wan_animate2_10s_stageA'
if U.exists(): shutil.rmtree(U)
U.mkdir();O=W/'base/output'
for n in ('ten_preview1','ten_part2','ten_part2b','fps30_lower','fps60_lower','fps60_free','fps30_same_motion'):
    if (O/n).exists(): shutil.copytree(O/n,U/'generated'/n)
for s,d in ((W/'ten_fin','finished_frames'),(W/'review10','checks'),(W/'fps60_rife','fps60_rife'),(W/'fps60_rife_free','fps60_rife_free'),(G/'lay10_arms','blender/arm_layer'),(G/'lay10_glasses','blender/glasses_layer'),(G/'out_fps','blender/fps_drivers')): shutil.copytree(s,U/d)
for p in (G/'g.blend',G/'out10/driver30_480.mp4'): shutil.copy(p,U/'blender')
(U/'video').mkdir();shutil.copy(W/'final/ten_preview_finished.mp4',U/'video');(U/'start_photo').mkdir();shutil.copy(W/'start/photo_b_480.png',U/'start_photo');(U/'logs').mkdir()
for p in list(W.glob('*.log'))+[W/'keys_ten.json']: shutil.copy(p,U/'logs')
for n in ('wan_animate2','blender_sunglasses'): shutil.copytree('/workspace/qira-valen/video/'+n,U/'scripts'/n,ignore=shutil.ignore_patterns('__pycache__'))
P=[p for p in sorted(U.rglob('*')) if p.is_file()];a.upload_folder(repo_id=r,folder_path=U,path_in_repo=B,commit_message='10-second continuity test, Stage A');i=a.repo_info(r,files_metadata=True);S={s.rfilename:s for s in i.siblings};bad=[]
for p in P:
    s=S.get(f'{B}/{p.relative_to(U)}');d=p.read_bytes()
    if not s or (hashlib.sha256(d).hexdigest()!=s.lfs.sha256 if s.lfs else hashlib.sha1(b'blob %d\0'%len(d)+d).hexdigest()!=s.blob_id): bad.append(p.name)
print('STAGE_A_BACKUP',len(P),'files bad',bad,'private',i.private,flush=True)
if not bad: shutil.rmtree(U)
