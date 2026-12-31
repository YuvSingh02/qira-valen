"""verify_b.py : compare the local Stage B backup folder with the full Hugging Face listing (repo_info shortens long lists). With --fix, upload only what is missing."""
import hashlib,sys,collections
from pathlib import Path
from huggingface_hub import HfApi
a=HfApi();r='yuvraj1205/qira-valen-private';U=Path('/workspace/wa2/upload_grwm_b');B='qira_v2/video/grwm_reel_stageB_final'
def chk():
    S={s.path:s for s in a.list_repo_tree(r,path_in_repo=B,recursive=True) if hasattr(s,'blob_id')};mis=[];dif=[]
    P=[p for p in sorted(U.rglob('*')) if p.is_file()]
    for p in P:
        s=S.get(f'{B}/{p.relative_to(U)}')
        if not s: mis.append(str(p.relative_to(U)));continue
        d=p.read_bytes()
        if (hashlib.sha256(d).hexdigest()!=s.lfs.sha256 if s.lfs else hashlib.sha1(b'blob %d\0'%len(d)+d).hexdigest()!=s.blob_id): dif.append(str(p.relative_to(U)))
    print('VERIFY local',len(P),'remote',len(S),'missing',len(mis),'different',len(dif),'private',a.repo_info(r).private,flush=True)
    print('missing by folder',collections.Counter('/'.join(m.split('/')[:2]) for m in mis),'different',dif[:10],flush=True);return mis,dif
print('repo_info list length',len(a.repo_info(r).siblings),flush=True)
m,d=chk()
if '--fix' in sys.argv and (m or d):
    a.upload_folder(repo_id=r,folder_path=U,path_in_repo=B,allow_patterns=m+d,commit_message='GRWM Reel: Stage B, missing files');chk()
print('VERIFY_END',flush=True)
