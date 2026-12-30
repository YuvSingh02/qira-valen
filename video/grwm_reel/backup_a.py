"""backup_a.py : private backup of Stage A of the GRWM Reel, every file hash compared."""
import hashlib,shutil
from pathlib import Path
from huggingface_hub import HfApi
a=HfApi();r='yuvraj1205/qira-valen-private';assert a.repo_info(r).private;W=Path('/workspace/wa2');G=Path('/workspace/sg');U=W/'upload_grwm_a';B='qira_v2/video/grwm_reel_stageA'
if U.exists(): shutil.rmtree(U)
U.mkdir();(U/'final').mkdir()
for p in sorted((W/'base/output').glob('r_s*')): shutil.copytree(p,U/'generated'/p.name)
for p in (W/'final').glob('r_s*.mp4'): shutil.copy(p,U/'final')
for p in (W/'final').glob('Qira_GRWM*'): shutil.copy(p,U/'final')
for n in ('refs','refs_f','refs_p','refs_v1','refs_v2','plate','cfg'): (W/'grwm'/n).exists() and shutil.copytree(W/'grwm'/n,U/'start_photos'/n)
for p in list((W/'grwm').glob('plate_*.png'))+list((W/'grwm').glob('refs*.json')): shutil.copy(p,U/'start_photos')
(U/'logs').mkdir();[shutil.copy(p,U/'logs') for p in (W/'grwm').glob('*.log')];(U/'blender').mkdir();shutil.copy(G/'v.blend',U/'blender');[shutil.copy(p,U/'blender') for p in (G/'reel').glob('*.mp4')];shutil.copytree(G/'reel/ref',U/'blender/ref')
shutil.copytree(W/'grwm/review',U/'checks');shutil.copytree('/workspace/qira-valen/video/grwm_reel',U/'scripts',ignore=shutil.ignore_patterns('__pycache__'))
P=[p for p in sorted(U.rglob('*')) if p.is_file()];a.upload_folder(repo_id=r,folder_path=U,path_in_repo=B,commit_message='GRWM Reel: Stage A');i=a.repo_info(r,files_metadata=True);S={s.rfilename:s for s in i.siblings};bad=[]
for p in P:
    s=S.get(f'{B}/{p.relative_to(U)}');d=p.read_bytes()
    if not s or (hashlib.sha256(d).hexdigest()!=s.lfs.sha256 if s.lfs else hashlib.sha1(b'blob %d\0'%len(d)+d).hexdigest()!=s.blob_id): bad.append(p.name)
print('STAGEA_BACKUP',len(P),'files bad',bad,'private',i.private,flush=True)
if not bad: shutil.rmtree(U)
