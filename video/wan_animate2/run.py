"""Wan Animate 2 (distilled, official settings: 10 steps, simple, shift 5, lcm, cfg 1). run.py CONFIG. 24 fps, 120 frames = the 5.0 s of the Blender clip. Stops before the cost limit."""
import json,sys,time,subprocess,shutil,urllib.request as u
from pathlib import Path
S='http://127.0.0.1:8402';W=Path('/workspace/wa2');C=json.load(open(Path(__file__).parent/sys.argv[1]));T0=int((W/C.get('clock','t0')).read_text());RATE=.662
spent=lambda:(time.time()-T0)/3600*RATE
assert spent()+C['expected_minutes']/60*RATE<C['limit_usd'],('would pass the limit',round(spent(),2))
call=lambda p,d=None:json.load(u.urlopen(u.Request(S+p,json.dumps(d).encode() if d else None,{'Content-Type':'application/json'})))
w,h,L=C['size'][0],C['size'][1],C['length'];I=W/'base/input';shutil.copy(C['reference'],I/'ref.png');subprocess.run(['ffmpeg','-y','-loglevel','error','-i',C['driver'],'-vf',f'scale={w}:{h}:flags=area','-c:v','libx264','-crf','8','-pix_fmt','yuv420p',str(I/'drive.mp4')],check=True)
NEG=json.load(open('/workspace/acfs/configs/phase8a_i2v_pilots.json'))['negative_mick'].split(', 8k')[0]
g={'u':('UNETLoader',dict(unet_name=C['model'],weight_dtype='default')),'te':('CLIPLoader',dict(clip_name='umt5_xxl_fp8_e4m3fn_scaled.safetensors',type='wan',device='default')),'vae':('VAELoader',dict(vae_name='wan_2.1_vae.safetensors')),'cv':('CLIPVisionLoader',dict(clip_name='clip_vision_h.safetensors')),
 'ref':('LoadImage',dict(image='ref.png')),'lv':('LoadVideo',dict(file='drive.mp4')),'vc':('GetVideoComponents',dict(video=['lv',0])),'f0':('ImageFromBatch',dict(image=['vc',0],batch_index=0,length=1)),
 'e1':('CLIPVisionEncode',dict(clip_vision=['cv',0],image=['ref',0],crop='none')),'e2':('CLIPVisionEncode',dict(clip_vision=['cv',0],image=['f0',0],crop='none')),
 'pos':('CLIPTextEncode',dict(clip=['te',0],text=C['character_prompt'])),'pose':('CLIPTextEncode',dict(clip=['te',0],text=C['motion_prompt'])),'neg':('CLIPTextEncode',dict(clip=['te',0],text=NEG)),
 'wa':('WanAnimate2ToVideo',dict(positive=['pos',0],negative=['neg',0],vae=['vae',0],width=w,height=h,length=L,batch_size=1,video_frame_offset=0,reference_image=['ref',0],pose_video=['vc',0],clip_vision_output=['e1',0],positive_pose=['pose',0],clip_vision_output_pose=['e2',0],pose_strength=C.get('pose_strength',1.),pose_start_percent=0.,pose_end_percent=1.,reference_image_strength=C.get('reference_strength',1.))),
 'ca':('WanAnimate2Cache',dict(model=['u',0],device=C.get('cache_device','gpu'),dtype='int8')),'sh':('ModelSamplingSD3',dict(model=['ca',0] if C['cache'] else ['u',0],shift=5.)),'si':('BasicScheduler',dict(model=['sh',0],scheduler='simple',steps=C['steps'],denoise=1.)),'sa':('KSamplerSelect',dict(sampler_name='lcm')),
 'sc':('SamplerCustom',dict(model=['sh',0],add_noise=True,noise_seed=C['seed'],cfg=1.,positive=['wa',0],negative=['wa',1],sampler=['sa',0],sigmas=['si',0],latent_image=['wa',2])),'tr':('TrimVideoLatent',dict(samples=['sc',0],trim_amount=['wa',3])),'de':('VAEDecode',dict(samples=['tr',0],vae=['vae',0])),'sv':('SaveImage',dict(images=['de',0],filename_prefix=f"{C['id']}/f"))}
if not C['cache']: g.pop('ca')
if C.get('continue'):  # next section: starts from one given picture and reads the movement from there; its first picture repeats the given one
    shutil.copy(C['continue']['frame'],I/'cont.png');g['ct']=('LoadImage',dict(image='cont.png'));g['wa'][1].update(continue_motion=['ct',0],video_frame_offset=C['continue']['index']+1)
if C.get('windows'):  # long clip, official template values: overlapping sections, sampled together and blended, the start photo kept in every section (numbers are picture frames)
    w=C['windows'];g['cw']=('ContextWindowsManual',dict(model=g['sh'][1]['model'],context_length=(w['length']-1)//4+1,context_overlap=w['overlap']//4,context_schedule='standard_static',context_stride=1,closed_loop=False,fuse_method=w.get('fuse','pyramid'),dim=2,freenoise=w.get('freenoise',True),cond_retain_index_list='0',split_conds_to_windows=False,latent_retain_index_list='',causal_window_fix=True));g['sh'][1]['model']=['cw',0]
g={k:dict(class_type=c,inputs=i) for k,(c,i) in g.items()};info=call('/object_info');miss=[v['class_type'] for v in g.values() if v['class_type'] not in info];assert not miss,miss
if '--nodes' in sys.argv: print(json.dumps({k:info[k]['input'] for k in ('WanAnimate2Cache','LoadVideo','SamplerCustom')})[:1500]);sys.exit()
O=W/'base/output'/C['id'];assert not O.exists(),'already made';(W/'sent').mkdir(exist_ok=True);json.dump(g,open(W/'sent'/f"{C['id']}.json",'w'),indent=1,ensure_ascii=False);t=time.time()
try: p=call('/prompt',{'prompt':g})['prompt_id']
except u.HTTPError as e: print(e.read()[:2500]);sys.exit(1)
pk=0
while not (r:=call(f'/history/{p}')):
    pk=max(pk,int(subprocess.run('nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits',shell=True,capture_output=True,text=True).stdout));time.sleep(2)
    if spent()>C['limit_usd']-.02: call('/interrupt',{});print('STOPPED at the cost limit');break
st=r[p]['status'] if r else {};print(C['id'],st.get('status_str'),round(time.time()-t),'s peak MiB',pk,'spent',round(spent(),2),flush=True)
if st.get('status_str')!='success': print(json.dumps(st)[-2500:]);sys.exit(1)
F=sorted(O.glob('*.png'));print('frames',len(F));(W/'final').mkdir(exist_ok=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(C.get('fps',24)),'-i',str(O/'f_%05d_.png'),'-frames:v',str(C.get('frames',120)),'-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','12','-preset','slow','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(W/'final'/f"{C['id']}.mp4")],check=True);print('RUN_DONE')
