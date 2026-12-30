"""backup_stage_b.py : private backup of the finished 10-second video (Stage B), every file hash compared."""
import hashlib,shutil
from pathlib import Path
from huggingface_hub import HfApi
a=HfApi();r='yuvraj1205/qira-valen-private';assert a.repo_info(r).private;W=Path('/workspace/wa2');G=Path('/workspace/sg');U=W/'upload_stage_b';B='qira_v2/video/wan_animate2_10s_final'
if U.exists(): shutil.rmtree(U)
U.mkdir();O=W/'base/output'
for n in ('b_grip480','b_smirk480','b_part1_720','b_part2_720'):
    if (O/n).exists(): shutil.copytree(O/n,U/'generated'/n)
for s,d in ((W/'b_fin','finished_30fps'),(W/'b_60','frames_60fps'),(W/'reviewB','checks'),(G/'ten720','blender/movement_720x1280'),(G/'lay10b','blender/arm_layer')): shutil.copytree(s,U/d)
for p in (G/'g2.blend',G/'g2s.blend',G/'out10/driver720.mp4',G/'out10/driver480b.mp4',G/'out10/smk480.mp4'): shutil.copy(p,U/'blender')
(U/'video').mkdir();[shutil.copy(p,U/'video') for p in (W/'final').glob('Qira_10s_720*.mp4')];(U/'start_photo').mkdir();[shutil.copy(W/'start'/n,U/'start_photo') for n in ('start_photo4.png','photo_b_480.png','photo_b_720.png')];(U/'logs').mkdir()
for p in [W/n for n in ('fullB.log','testsB.log','server6.log','keys_b.json','keys_b1.json')]: shutil.copy(p,U/'logs')
for n in ('wan_animate2','blender_sunglasses'): shutil.copytree('/workspace/qira-valen/video/'+n,U/'scripts'/n,ignore=shutil.ignore_patterns('__pycache__'))
P=[p for p in sorted(U.rglob('*')) if p.is_file()];a.upload_folder(repo_id=r,folder_path=U,path_in_repo=B,commit_message='10-second video, final');i=a.repo_info(r,files_metadata=True);S={s.rfilename:s for s in i.siblings};bad=[]
for p in P:
    s=S.get(f'{B}/{p.relative_to(U)}');d=p.read_bytes()
    if not s or (hashlib.sha256(d).hexdigest()!=s.lfs.sha256 if s.lfs else hashlib.sha1(b'blob %d\0'%len(d)+d).hexdigest()!=s.blob_id): bad.append(p.name)
print('STAGE_B_BACKUP',len(P),'files bad',bad,'private',i.private,flush=True)
if not bad: shutil.rmtree(U)
