"""Start photo 2: (1) face from the approved V2 master, placed by moving, turning and even scaling only; (2) glasses arms pointing down and back as in Blender, plain dark lenses, clean top; (3) light Krea V2 LoRA pass over the joined areas only. Writes start/s2_*.png"""
import json,time,sys,urllib.request as u,cv2,numpy as np
from pathlib import Path
sys.argv=['x'];from identity import face
S='http://127.0.0.1:8388';W=Path('/workspace/wa2/start');I=Path('/workspace/acfs-env/ComfyUI/input');O=Path('/workspace/acfs-env/ComfyUI/output')
call=lambda p,d=None:json.load(u.urlopen(u.Request(S+p,json.dumps(d).encode() if d else None,{'Content-Type':'application/json'})))
def krea(img,mask,box,scale,prompt,seed,dn,lora=.8):
    x0,y0,x1,y1=box;w,h=int((x1-x0)*scale)//16*16,int((y1-y0)*scale)//16*16;cv2.imwrite(str(I/'wa2_c.png'),cv2.resize(img[y0:y1,x0:x1],(w,h),interpolation=cv2.INTER_CUBIC));cv2.imwrite(str(I/'wa2_cm.png'),cv2.merge([cv2.resize(mask[y0:y1,x0:x1],(w,h))]*3))
    j={'1':('UNETLoader',dict(unet_name='krea2_turbo_fp8_scaled.safetensors',weight_dtype='default')),'2':('CLIPLoader',dict(clip_name='qwen3vl_4b_fp8_scaled.safetensors',type='krea2',device='default')),'3':('VAELoader',dict(vae_name='wan_2.1_vae.safetensors')),'4':('CLIPTextEncode',dict(text=prompt,clip=['2',0])),'5':('ConditioningZeroOut',dict(conditioning=['4',0])),'10':('LoadImage',dict(image='wa2_c.png')),'12':('LoadImageMask',dict(image='wa2_cm.png',channel='red')),'11':('VAEEncode',dict(pixels=['10',0],vae=['3',0])),'13':('SetLatentNoiseMask',dict(samples=['11',0],mask=['12',0])),'28':('LoraLoaderModelOnly',dict(lora_name='qira/Q1r4V4l3n_krea2_v2_000001500.safetensors',strength_model=lora,model=['1',0])),'7':('KSampler',dict(seed=seed,steps=8,cfg=1,sampler_name='er_sde',scheduler='simple',denoise=dn,model=['28',0],positive=['4',0],negative=['5',0],latent_image=['13',0])),'8':('VAEDecode',dict(samples=['7',0],vae=['3',0])),'20':('SaveImage',dict(images=['8',0],filename_prefix='wa2/s2'))}
    p=call('/prompt',{'prompt':{k:dict(class_type=c,inputs=v) for k,(c,v) in j.items()}})['prompt_id']
    while not (r:=call(f'/history/{p}')): time.sleep(.3)
    assert r[p]['status']['status_str']=='success',r[p]['status'];z=[q for o in r[p]['outputs'].values() for q in o.get('images',[])][0];b=cv2.resize(cv2.imread(str(O/z['subfolder']/z['filename'])),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA);m=mask[y0:y1,x0:x1,None]/255.;o=img.copy();o[y0:y1,x0:x1]=(b*m+img[y0:y1,x0:x1]*(1-m)).round().astype(np.uint8);return o
a=cv2.imread(str(W/'fixed_0.png'));H,Wd=a.shape[:2]
# ---- glasses: plain dark lenses
for x0,x1 in ((296,436),(470,606)):
    g=cv2.cvtColor(a[925:1015,x0:x1],cv2.COLOR_BGR2GRAY);k=((g>38)&(g<125)).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(k);c=max(range(1,n),key=lambda i:st[i,4]);k=cv2.morphologyEx((l==c).astype(np.uint8)*255,cv2.MORPH_CLOSE,np.ones((13,13),np.uint8));print('lens px',int((k>0).sum()))
    y=np.linspace(0,1,90)[:,None,None];t=np.array([40,37,37])*(1-y)+np.array([25,23,23])*y;m=cv2.GaussianBlur(k,(0,0),1)[...,None]/255.;a[925:1015,x0:x1]=(t*m+a[925:1015,x0:x1]*(1-m)).astype(np.uint8)
# ---- arms: seen from the front they run down and back below the frame
s=4;lay=np.zeros((H*s,Wd*s),np.uint8);hi=lay.copy()
for P in (((294,990),(298,1030),(303,1066),(309,1080)),((603,990),(599,1030),(594,1066),(588,1080))):
    P=np.array(P,float);t=np.linspace(0,1,60);c=np.stack([np.interp(t,[0,.45,.85,1],P[:,i]) for i in (0,1)],1)
    for q,p in enumerate(c): r=4.2-.9*t[q]+(.9*max(0,(t[q]-.75)/.25));cv2.circle(lay,tuple((p*s).astype(int)),int(r*s),255,-1);cv2.circle(hi,tuple(((p-[1.6,0])*s).astype(int)),int(.6*s),255,-1)
lay,hi=(cv2.resize(cv2.GaussianBlur(x,(0,0),2),(Wd,H),interpolation=cv2.INTER_AREA)/255. for x in (lay,hi));sh=cv2.GaussianBlur(np.roll(lay,(4,7),(0,1)),(0,0),5)[...,None]
a=(a*(1-.28*sh));a=a*(1-lay[...,None])+np.array([17,16,17])*lay[...,None];a=np.clip(a+hi[...,None]*lay[...,None]*42,0,255).astype(np.uint8)
# ---- face from the approved master
mb,mL,_=face('/workspace/hf/v2/hairstyle_references/QIRA_V2_hairref_1_original_wavy.png');sb,sL,_=face(W/'fixed_0.png');sL=sL*Wd/sb.shape[1]
ix=list(range(36,48))+[27,30,33,4,8,12];A,B=mL[ix],sL[ix];ma,mc=A.mean(0),B.mean(0);U,D,Vt=np.linalg.svd((B-mc).T@(A-ma));R=U@np.diag([1,np.sign(np.linalg.det(U@Vt))])@Vt;k=(D*[1,np.sign(np.linalg.det(U@Vt))]).sum()/((A-ma)**2).sum();M=np.hstack([k*R,(mc-k*R@ma)[:,None]]);sig=.5/k
f=cv2.warpAffine(cv2.GaussianBlur(mb,(0,0),max(.01,sig*.55)),M,(Wd,H),flags=cv2.INTER_AREA);L=(M[:,:2]@mL.T).T+M[:,2];ed=np.hypot(*(L[42:48].mean(0)-L[36:42].mean(0)));print('scale',round(k,3),'eye distance px',round(ed,1),'turn',round(float(np.degrees(np.arctan2(R[1,0],R[0,0]))),2))
top=L[17:27]+[0,-.30*ed];jaw=L[1:16]+(L[1:16]-L[30])*.015;m=np.zeros((H,Wd),np.uint8);cv2.fillConvexPoly(m,cv2.convexHull(np.vstack([jaw,top]).astype(np.int32)),255);m=cv2.erode(m,np.ones((5,5),np.uint8));w=cv2.GaussianBlur(m,(0,0),.05*ed)[...,None]/255.
la,lf=(cv2.cvtColor(x,cv2.COLOR_BGR2LAB).astype(np.float32) for x in (a,f));mm=(m>0).astype(np.float32);bl=lambda x:cv2.GaussianBlur(x*mm[...,None],(0,0),.45*ed)/np.maximum(cv2.GaussianBlur(mm,(0,0),.45*ed),1e-3)[...,None];lf=np.clip(lf+.85*(bl(la)-bl(lf)),0,255).astype(np.uint8);f=cv2.cvtColor(lf,cv2.COLOR_LAB2BGR);p=(f*w+a*(1-w)).astype(np.uint8);cv2.imwrite(str(W/'s2_paste.png'),p)
# ---- light Krea pass over the glasses/top repair, then over face and hairline
gm=np.zeros((H,Wd),np.uint8);gm[745:925,235:345]=255;gm[745:925,560:660]=255;gm[1000:1092,278:322]=255;gm[1000:1092,575:620]=255;gm=cv2.GaussianBlur(gm,(0,0),6)
GP="Q1r4V4l3n, a 25-year-old woman in a fitted ivory ribbed short-sleeve top holds black rectangular sunglasses in front of her chest with both hands, fingertips on the hinges, the thin black arms hanging down behind the frame. Close view of hands, dark lenses and fine rib-knit fabric, soft window daylight, natural unretouched photo."
p=krea(p,gm,(176,700,720,1100),1.7,GP,840101,.22)
fm=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3),np.uint8),iterations=int(.14*ed)),(0,0),.06*ed)
FP="Q1r4V4l3n, a 25-year-old woman with hazel-green eyes and dark brown hair in a messy bun with face-framing curtain bangs, wearing an ivory ribbed top. Portrait, facing the camera, calm face with a very slight closed-lip smile. Light natural freckles, visible skin pores, real skin texture. Soft window daylight from the left, plain warm beige plaster wall, natural unretouched photo."
for n,sd,dn in (('s2_a',840201,.2),('s2_b',840202,.3),('s2_c',840203,.4),('s2_d',840204,.5)): cv2.imwrite(str(W/f'{n}.png'),krea(p,fm,(184,90,696,730),1.75,FP,sd,dn))
cv2.imwrite(str(W/'s2_glasses.jpg'),cv2.resize(p[700:1110,150:750],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),[1,92]);print('S2_OK')
