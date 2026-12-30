"""Download the image-to-video models and check size and sha256 against the live public records."""
import json,hashlib,os,shutil
from pathlib import Path
from huggingface_hub import HfApi,hf_hub_download
C=json.load(open('/workspace/acfs/configs/phase8a_models.json'))['sets'];O=Path('/workspace/wan_i2v/models')
for f in C['core_fp16']+C['mick_style_loras']:
    name=f['file'].split('/')[-1];dst=O/('loras' if 'loras' in f['dest'] else 'diffusion_models')/name
    m=[s for s in HfApi().model_info(f['repo'],files_metadata=True).siblings if s.rfilename==f['file']][0]
    assert m.size==f['bytes'] and m.lfs.sha256.startswith(f['sha256']),('record changed',name)
    if not dst.exists():
        p=hf_hub_download(f['repo'],f['file'],local_dir='/workspace/wan_i2v/dl');shutil.move(p,dst)
    h=hashlib.sha256()
    with open(dst,'rb') as g:
        while c:=g.read(1<<24): h.update(c)
    assert h.hexdigest()==m.lfs.sha256,('BAD HASH',name);print('ok',name,h.hexdigest(),flush=True)
print('FETCH_OK')
