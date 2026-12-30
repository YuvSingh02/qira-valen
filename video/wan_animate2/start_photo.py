"""Start photo of Qira in the pose of Blender frame 1: image-to-image with the unchanged Krea V2 LoRA setup (Krea ComfyUI, port 8388). start_photo.py [round]"""
import json,sys,time,shutil,hashlib,urllib.request as u
from pathlib import Path
import cv2
S='http://127.0.0.1:8388';W=Path('/workspace/wa2/start');W.mkdir(parents=True,exist_ok=True);O=Path('/workspace/acfs-env/ComfyUI/output');I=Path('/workspace/acfs-env/ComfyUI/input')
call=lambda p,d=None:json.load(u.urlopen(u.Request(S+p,json.dumps(d).encode() if d else None,{'Content-Type':'application/json'})))
C=json.load(open(Path(__file__).parent/'start_photo.json'));w,h=C['size'];a=cv2.imread('/workspace/sg/frames/0001.png');cv2.imwrite(str(I/'wa2_blender_f1.png'),cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA));L=[]
for x in C['rounds'][sys.argv[1] if len(sys.argv)>1 else '1']:
    g={'1':('UNETLoader',dict(unet_name='krea2_turbo_fp8_scaled.safetensors',weight_dtype='default')),'2':('CLIPLoader',dict(clip_name='qwen3vl_4b_fp8_scaled.safetensors',type='krea2',device='default')),'3':('VAELoader',dict(vae_name='wan_2.1_vae.safetensors')),
     '4':('CLIPTextEncode',dict(text=C['prompt'],clip=['2',0])),'5':('ConditioningZeroOut',dict(conditioning=['4',0])),'10':('LoadImage',dict(image='wa2_blender_f1.png')),'11':('VAEEncode',dict(pixels=['10',0],vae=['3',0])),
     '28':('LoraLoaderModelOnly',dict(lora_name='qira/Q1r4V4l3n_krea2_v2_000001500.safetensors',strength_model=.8,model=['1',0])),
     '7':('KSampler',dict(seed=x['seed'],steps=8,cfg=1,sampler_name='er_sde',scheduler='simple',denoise=x['denoise'],model=['28',0],positive=['4',0],negative=['5',0],latent_image=['11',0])),'8':('VAEDecode',dict(samples=['7',0],vae=['3',0])),'20':('SaveImage',dict(images=['8',0],filename_prefix=f"wa2/{x['id']}"))}
    g={k:dict(class_type=c,inputs=i) for k,(c,i) in g.items()};t=time.time();p=call('/prompt',{'prompt':g})['prompt_id']
    while not (r:=call(f'/history/{p}')): time.sleep(.5)
    st=r[p]['status']['status_str'];assert st=='success',r[p]['status'];z=[i for o in r[p]['outputs'].values() for i in o.get('images',[])][0];f=W/f"{x['id']}.png";shutil.copy(O/z['subfolder']/z['filename'],f);json.dump(g,open(W/f"{x['id']}.json",'w'),indent=1);print('OK',x,round(time.time()-t,1),hashlib.sha256(f.read_bytes()).hexdigest()[:12],flush=True)
print('START_DONE')
