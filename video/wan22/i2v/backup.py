"""Copy the image-to-video results (no public models) to the private repo and compare every hash with the remote record."""
import hashlib,shutil,json
from pathlib import Path
from huggingface_hub import HfApi
a=HfApi();r='yuvraj1205/qira-valen-private';assert a.repo_info(r).private;W=Path('/workspace/wan_i2v');B='qira_v2/video/wan22/i2v_test1';U=W/'upload'
if U.exists(): shutil.rmtree(U)
for s,d in (('base/output/i2v','raw'),('final','final'),('review','review'),('sent','sent'),('base/input','start_photos_832x1040')): shutil.copytree(W/s,U/d)
(U/'logs').mkdir()
for n in ('go.log','server.log','runs.json','clips.json','pose.json','verify.log','start.txt','m1.log','m3.log','m4.log'): shutil.copy(W/n,U/'logs'/n)
H=Path('/workspace/qira-valen/video/wan22/i2v');shutil.copytree(H,U/'scripts_and_report',ignore=shutil.ignore_patterns('__pycache__'))
P=[p for p in sorted(U.rglob('*')) if p.is_file()];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
(U/'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.relative_to(U)}\n' for p in P));P.append(U/'SHA256SUMS')
a.upload_folder(repo_id=r,folder_path=U,path_in_repo=B,commit_message='WAN image-to-video test 1: three clips')
i=a.repo_info(r,files_metadata=True);S={s.rfilename:s for s in i.siblings};bad=[]
for p in P:
    s=S.get(f'{B}/{p.relative_to(U)}');d=p.read_bytes()
    if not s or (hashlib.sha256(d).hexdigest()!=s.lfs.sha256 if s.lfs else hashlib.sha1(b'blob %d\0'%len(d)+d).hexdigest()!=s.blob_id): bad.append(p.name)
print('I2V_BACKUP',len(P),'files bad',bad,'private',i.private)
print('other private repo still private:',all(m.private for m in a.list_models(author='yuvraj1205')),[(m.id,m.private) for m in a.list_models(author='yuvraj1205')])
