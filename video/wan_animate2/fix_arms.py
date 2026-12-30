"""Remove the two upright arms of the glasses from the chosen start photo: only the masked strips are repainted, everything else keeps its pixels."""
import json,time,shutil,urllib.request as u
from pathlib import Path
import cv2,numpy as np
S='http://127.0.0.1:8388';W=Path('/workspace/wa2/start');I=Path('/workspace/acfs-env/ComfyUI/input');O=Path('/workspace/acfs-env/ComfyUI/output');a=cv2.imread(str(W/'r2_e.png'));g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY);m=np.zeros(g.shape,np.uint8)
for x0,x1,y0,y1 in ((262,345,752,914),(562,645,752,914)):
    k=(g[y0:y1,x0:x1]<120).astype(np.uint8)*255;m[y0:y1,x0:x1]=cv2.dilate(k,np.ones((11,11),np.uint8))
m[914:]=0;f=a.copy()
for x0,x1,d in ((262,345,64),(562,645,-64)):  # first fill: fabric copied from beside the arm (towards the middle), never from the black frame below
    src=a[752:914,x0+d:x1+d].copy();k=np.clip((np.arange(162)-55)/20.,0,1)[:,None,None];src=src*k+a[810:972,x0+d:x1+d]*(1-k);M=cv2.GaussianBlur(m,(0,0),1.5)[752:914,x0:x1,None]/255.;f[752:914,x0:x1]=(src*M+a[752:914,x0:x1]*(1-M)).astype(np.uint8)
cv2.imwrite(str(I/'wa2_fill.png'),f);s=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9),np.uint8)),(0,0),4);cv2.imwrite(str(I/'wa2_mask.png'),cv2.merge([s]*3))
call=lambda p,d=None:json.load(u.urlopen(u.Request(S+p,json.dumps(d).encode() if d else None,{'Content-Type':'application/json'})));L=[]
P="Q1r4V4l3n, a 25-year-old woman wearing a fitted ivory ribbed short-sleeve top. Close view of the plain ivory rib-knit fabric with fine vertical ribs, soft window daylight, natural unretouched photo."
for i,(sd,dn) in enumerate(((820101,.2),(820102,.3))):
    j={'1':('UNETLoader',dict(unet_name='krea2_turbo_fp8_scaled.safetensors',weight_dtype='default')),'2':('CLIPLoader',dict(clip_name='qwen3vl_4b_fp8_scaled.safetensors',type='krea2',device='default')),'3':('VAELoader',dict(vae_name='wan_2.1_vae.safetensors')),'4':('CLIPTextEncode',dict(text=P,clip=['2',0])),'5':('ConditioningZeroOut',dict(conditioning=['4',0])),'10':('LoadImage',dict(image='wa2_fill.png')),'12':('LoadImageMask',dict(image='wa2_mask.png',channel='red')),'11':('VAEEncode',dict(pixels=['10',0],vae=['3',0])),'13':('SetLatentNoiseMask',dict(samples=['11',0],mask=['12',0])),'28':('LoraLoaderModelOnly',dict(lora_name='qira/Q1r4V4l3n_krea2_v2_000001500.safetensors',strength_model=.8,model=['1',0])),'7':('KSampler',dict(seed=sd,steps=8,cfg=1,sampler_name='er_sde',scheduler='simple',denoise=dn,model=['28',0],positive=['4',0],negative=['5',0],latent_image=['13',0])),'8':('VAEDecode',dict(samples=['7',0],vae=['3',0])),'20':('SaveImage',dict(images=['8',0],filename_prefix='wa2/fix'))}
    p=call('/prompt',{'prompt':{k:dict(class_type=c,inputs=v) for k,(c,v) in j.items()}})['prompt_id']
    while not (r:=call(f'/history/{p}')): time.sleep(.5)
    assert r[p]['status']['status_str']=='success',r[p]['status'];z=[q for o in r[p]['outputs'].values() for q in o.get('images',[])][0];b=cv2.imread(str(O/z['subfolder']/z['filename']));w=(cv2.GaussianBlur(cv2.dilate(m,np.ones((7,7),np.uint8)),(0,0),3)/255.)[...,None];c=(b*w+a*(1-w)).astype(np.uint8);cv2.imwrite(str(W/f'fixed_{i+1}.png'),c);L.append(c[640:1100,150:760])
cv2.imwrite(str(W/'fixed_0.png'),f);cv2.imwrite(str(W/'start_photo.png'),f);L.insert(0,f[640:1100,150:760])  # fixed_0: copied fabric only, no repaint
cv2.imwrite(str(W/'fix.jpg'),np.hstack([a[640:1100,150:760]]+L),[1,92]);cv2.imwrite(str(W/'full.jpg'),np.hstack([cv2.imread(str(W/f'fixed_{i}.png')) for i in (0,1)]),[1,90]);print('FIX_OK')
