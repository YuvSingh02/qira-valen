"""Prove that the WAN text-to-video cache is only public, re-downloadable files that nothing else uses. Deletes nothing."""
import os,json,sys,hashlib
from pathlib import Path
from huggingface_hub import HfApi
D=Path('/workspace/.hf_home/hub/models--ai-toolkit--Wan2.2-T2V-A14B-Diffusers-bf16');REPO='ai-toolkit/Wan2.2-T2V-A14B-Diffusers-bf16'
i=HfApi(token=False).model_info(REPO,files_metadata=True);print('public without a login:',not i.private,'| gated:',i.gated)
R={s.rfilename:(s.size,(s.lfs.sha256 if s.lfs else s.blob_id)) for s in i.siblings}
bad=0;n=0;blobs=set()
for s in (D/'snapshots').iterdir():
    for p in s.rglob('*'):
        if p.is_dir(): continue
        rel=str(p.relative_to(s));b=p.resolve();blobs.add(b);n+=1;h=hashlib.sha256()
        if rel not in R: print('NOT IN PUBLIC REPO',rel);bad+=1;continue
        sz,want=R[rel]
        if len(want)==64:
            with open(b,'rb') as f:
                while c:=f.read(1<<24): h.update(c)
            ok=h.hexdigest()==want
        else: d=b.read_bytes();ok=hashlib.sha1(b'blob %d\0'%len(d)+d).hexdigest()==want
        if not ok or b.stat().st_size!=sz: print('DIFFERENT',rel);bad+=1
extra=[str(p) for p in D.rglob('*') if p.is_file() and not p.is_symlink() and p.resolve() not in blobs and 'refs' not in p.parts]
print('files',n,'bad',bad,'other files in folder',extra)
hard=[str(b) for b in blobs if b.stat().st_nlink>1];print('hard links elsewhere',hard)
links=[]
for r,ds,fs in os.walk('/workspace'):
    if r.startswith(str(D)): ds[:]=[];continue
    for x in ds+fs:
        p=os.path.join(r,x)
        if os.path.islink(p) and str(D) in os.path.realpath(p): links.append(p)
print('links from elsewhere',links);print('SAFE' if not(bad or extra or hard or links) else 'NOT SAFE')
