"""Krea V2 LoRA photos of Qira in sunglasses, front and 30 degrees, only as a visual yardstick for the video (unchanged Krea settings, port 8388)."""
import json,time,shutil,urllib.request as u
from pathlib import Path
S='http://127.0.0.1:8388';W=Path('/workspace/wa2/start');O=Path('/workspace/acfs-env/ComfyUI/output');call=lambda p,d=None:json.load(u.urlopen(u.Request(S+p,json.dumps(d).encode() if d else None,{'Content-Type':'application/json'})))
B="Q1r4V4l3n, a 25-year-old woman with dark brown hair in an elegant messy bun with face-framing curtain bangs, wearing a fitted ivory ribbed short-sleeve top and glossy black rectangular acetate sunglasses with dark lenses. Vertical 50mm photo, chest up. %s Light natural freckles, visible skin pores, real skin texture. Soft window daylight from the left, plain warm beige plaster wall, natural unretouched photo."
V={'ys_front':"She faces the camera with a subtle one-sided closed-lip smirk.",'ys_turn':"Her head is turned about thirty degrees to the left of the picture, towards the window, in three-quarter view, lips closed, calm."}
for n,t in V.items():
    for sd in (850101,850102):
        g={'1':('UNETLoader',dict(unet_name='krea2_turbo_fp8_scaled.safetensors',weight_dtype='default')),'2':('CLIPLoader',dict(clip_name='qwen3vl_4b_fp8_scaled.safetensors',type='krea2',device='default')),'3':('VAELoader',dict(vae_name='wan_2.1_vae.safetensors')),'4':('CLIPTextEncode',dict(text=B%t,clip=['2',0])),'5':('ConditioningZeroOut',dict(conditioning=['4',0])),'6':('EmptySD3LatentImage',dict(width=864,height=1152,batch_size=1)),'28':('LoraLoaderModelOnly',dict(lora_name='qira/Q1r4V4l3n_krea2_v2_000001500.safetensors',strength_model=.8,model=['1',0])),'7':('KSampler',dict(seed=sd,steps=8,cfg=1,sampler_name='er_sde',scheduler='simple',denoise=1,model=['28',0],positive=['4',0],negative=['5',0],latent_image=['6',0])),'8':('VAEDecode',dict(samples=['7',0],vae=['3',0])),'20':('SaveImage',dict(images=['8',0],filename_prefix='wa2/'+n))}
        p=call('/prompt',{'prompt':{k:dict(class_type=c,inputs=v) for k,(c,v) in g.items()}})['prompt_id']
        while not (r:=call(f'/history/{p}')): time.sleep(.5)
        assert r[p]['status']['status_str']=='success',r[p]['status'];z=[q for o in r[p]['outputs'].values() for q in o.get('images',[])][0];shutil.copy(O/z['subfolder']/z['filename'],W/f'{n}_{sd}.png');print('OK',n,sd,flush=True)
u.urlopen(u.Request(S+'/free',b'{"unload_models":true,"free_memory":true}',{'Content-Type':'application/json'}));print('YARD_OK')
