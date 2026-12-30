"""Compatibility check only. Builds the graphs and asks ComfyUI to validate them. Refuses to submit if the WAN models are present, so nothing can be generated."""
import json,sys,urllib.request as u,urllib.error
from pathlib import Path
import cv2
H=Path(__file__).parent;C=json.load(open(H/'tests.json'));B=Path('/workspace/wan_i2v/base/input');S='http://127.0.0.1:8401'
D=Path('/workspace/production/posts02_08/deliver')
NEG=json.load(open('/workspace/acfs/configs/phase8a_i2v_pilots.json'))['negative_mick']+' '+C['negative_add']
def src(s):
    if s.startswith('/'): return Path(s)
    p,n=s.split('/');return next(D.glob(f'Post_{p[4:]}_*'))/'originals_selected'/n
def graph(t,mode):
    w,h=C['size'];m=C['models'];g={}
    def n(i,c,**k): g[i]={'class_type':c,'inputs':k};return [i,0]
    clip=n('te','CLIPLoader',clip_name='umt5_xxl_fp8_e4m3fn_scaled.safetensors',type='wan',device='default');vae=n('vae','VAELoader',vae_name='wan_2.1_vae.safetensors')
    pos=n('pos','CLIPTextEncode',clip=clip,text=('Instareal, ' if mode=='mick' else '')+t['prompt']);neg=n('neg','CLIPTextEncode',clip=clip,text=NEG)
    n('img','LoadImage',image=t['id']+'.png');n('i2v','WanImageToVideo',positive=pos,negative=neg,vae=vae,start_image=['img',0],width=w,height=h,length=C['frames'],batch_size=1)
    M={}
    for e in ('high','low'):
        x=n('u'+e,'UNETLoader',unet_name=m[e],weight_dtype='default')
        if mode=='mick':
            for j,(f,s) in enumerate((m['speed_lora'],m['realism_lora'][e])): x=n(f'l{e}{j}','LoraLoaderModelOnly',model=x,lora_name=f,strength_model=s)
        else: x=n('s'+e,'ModelSamplingSD3',model=x,shift=5.0)
        M[e]=x
    if mode=='mick':
        M['low']=n('nag','WanVideoNAG',model=M['low'],conditioning=neg,nag_scale=11.0,nag_alpha=.25,nag_tau=2.5,input_type='default');st,cfg,sm,sc,sp,add2,left=8,1.0,'res_2s','beta57',3,'enable','disable'
    else: st,cfg,sm,sc,sp,add2,left=20,3.5,'euler','simple',10,'disable','enable'
    k=dict(positive=['i2v',0],negative=['i2v',1],steps=st,cfg=cfg,sampler_name=sm,scheduler=sc,noise_seed=t['seed'])
    a=n('k1','KSamplerAdvanced',model=M['high'],latent_image=['i2v',2],add_noise='enable',start_at_step=0,end_at_step=sp,return_with_leftover_noise=left,**k)
    b=n('k2','KSamplerAdvanced',model=M['low'],latent_image=a,add_noise=add2,start_at_step=sp,end_at_step=10000,return_with_leftover_noise='disable',**k)
    n('out','VHS_VideoCombine',images=n('dec','VAEDecode',samples=b,vae=vae),frame_rate=C['fps'],loop_count=0,filename_prefix=f"i2v/{t['id']}_{mode}",format='video/h264-mp4',pingpong=False,save_output=True,pix_fmt='yuv420p',crf=8,save_metadata=True,trim_to_audio=False)
    return g
if __name__=='__main__':
    info=json.load(u.urlopen(S+'/object_info'));print('node types',len(info))
    have=info['UNETLoader']['input']['required']['unet_name'][0]
    if any('i2v' in str(x) for x in have): sys.exit('WAN I2V models present: check refuses to submit')
    for t in C['tests']:
        p=src(t['source']);a=cv2.imread(str(p));assert a.shape[:2]==(1280,1024),a.shape
        cv2.imwrite(str(B/(t['id']+'.png')),cv2.resize(a,tuple(C['size']),interpolation=cv2.INTER_AREA));print(t['id'],p.parent.parent.name,p.name)
        for mode in ('mick','official'):
            g=graph(t,mode);miss=sorted({v['class_type'] for v in g.values()}-set(info))
            try: r=json.load(u.urlopen(u.Request(S+'/prompt',json.dumps({'prompt':g}).encode(),{'Content-Type':'application/json'})));print('UNEXPECTED: accepted',r)
            except urllib.error.HTTPError as e:
                r=json.loads(e.read());er=[(x['type'],x.get('extra_info',{}).get('input_name'),str(x.get('extra_info',{}).get('received_value'))[:70]) for v in r.get('node_errors',{}).values() for x in v['errors']]
                print(' ',mode,'missing nodes',miss,'| problems:',er or r['error'])
