"""kr.py JOBS.json : Krea V2 (unchanged settings) inside a mask, everything outside stays exactly the given picture. Job: id, init, mask, prompt, seeds, denoise, lora (0.8 or 0), base (picture outside the mask)."""
import json,sys,time,shutil,urllib.request as u
from pathlib import Path
import cv2,numpy as np
S='http://127.0.0.1:8388';O=Path('/workspace/acfs-env/ComfyUI/output');I=Path('/workspace/acfs-env/ComfyUI/input')
call=lambda p,d=None:json.load(u.urlopen(u.Request(S+p,json.dumps(d).encode() if d else None,{'Content-Type':'application/json'})))
while 1:
    try: call('/system_stats');break
    except Exception: time.sleep(1)
for J in json.load(open(sys.argv[1])):
    a=cv2.imread(J['init']);m=cv2.imread(J['mask'],0);h,w=a.shape[:2];cv2.imwrite(str(I/'kr_i.png'),a);cv2.imwrite(str(I/'kr_m.png'),cv2.merge([m,m,m]));B=cv2.imread(J.get('base',J['init']))
    for sd in J['seeds']:
        f=Path(J['out'])/f"{J['id']}_{sd}.png"
        if f.exists(): continue
        g={'1':('UNETLoader',dict(unet_name='krea2_turbo_fp8_scaled.safetensors',weight_dtype='default')),'2':('CLIPLoader',dict(clip_name='qwen3vl_4b_fp8_scaled.safetensors',type='krea2',device='default')),'3':('VAELoader',dict(vae_name='wan_2.1_vae.safetensors')),
         '4':('CLIPTextEncode',dict(text=J['prompt'],clip=['2',0])),'5':('ConditioningZeroOut',dict(conditioning=['4',0])),'10':('LoadImage',dict(image='kr_i.png')),'11':('VAEEncode',dict(pixels=['10',0],vae=['3',0])),'12':('LoadImageMask',dict(image='kr_m.png',channel='red')),'13':('SetLatentNoiseMask',dict(samples=['11',0],mask=['12',0])),
         '28':('LoraLoaderModelOnly',dict(lora_name='qira/Q1r4V4l3n_krea2_v2_000001500.safetensors',strength_model=J.get('lora',.8),model=['1',0])),
         '7':('KSampler',dict(seed=sd,steps=8,cfg=1,sampler_name='er_sde',scheduler='simple',denoise=J['denoise'],model=['28',0],positive=['4',0],negative=['5',0],latent_image=['13',0])),'8':('VAEDecode',dict(samples=['7',0],vae=['3',0])),'20':('SaveImage',dict(images=['8',0],filename_prefix=f"grwm/{J['id']}"))}
        g={k:dict(class_type=c,inputs=i) for k,(c,i) in g.items()};t=time.time();p=call('/prompt',{'prompt':g})['prompt_id']
        while not (r:=call(f'/history/{p}')): time.sleep(.3)
        st=r[p]['status'];assert st['status_str']=='success',st;z=[i for o in r[p]['outputs'].values() for i in o.get('images',[])][0];o=cv2.imread(str(O/z['subfolder']/z['filename'])).astype(np.float32)
        k=cv2.GaussianBlur(cv2.erode(m,np.ones((9,9))),(0,0),6).astype(np.float32)[...,None]/255;f.parent.mkdir(parents=True,exist_ok=True);cv2.imwrite(str(f),(o*k+B*(1-k)).round().clip(0,255).astype(np.uint8));json.dump(dict(J,seed=sd),open(str(f)[:-3]+'json','w'));print('OK',f.name,round(time.time()-t,1),flush=True)
print('KR_DONE',sys.argv[1])
