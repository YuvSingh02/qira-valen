"""Start photo 2, final: no Krea repaint after the face is placed, because every pass moved the face away from the master (0.20 -> 0.37 to 0.47).
(1) face from the approved V2 master, placed by moving, turning and even scaling only; (2) glasses arms pointing down and back as in Blender, plain dark lenses, clean top; (3) the old upright arms are filled with matching fabric from the same photo. '--krea' repeats the rejected passes. Writes start/start_photo2.png"""
import json,time,sys,urllib.request as u,cv2,numpy as np
from pathlib import Path
KREA='--krea' in sys.argv;V4='--v4' in sys.argv;V3='--v3' in sys.argv or V4;sys.argv=['x'];from identity import face
S='http://127.0.0.1:8388';W=Path('/workspace/wa2/start');I=Path('/workspace/acfs-env/ComfyUI/input');O=Path('/workspace/acfs-env/ComfyUI/output')
call=lambda p,d=None:json.load(u.urlopen(u.Request(S+p,json.dumps(d).encode() if d else None,{'Content-Type':'application/json'})))
def krea(img,mask,box,scale,prompt,seed,dn,lora=.8):
    x0,y0,x1,y1=box;w,h=int((x1-x0)*scale)//16*16,int((y1-y0)*scale)//16*16;cv2.imwrite(str(I/'wa2_c.png'),cv2.resize(img[y0:y1,x0:x1],(w,h),interpolation=cv2.INTER_CUBIC));cv2.imwrite(str(I/'wa2_cm.png'),cv2.merge([cv2.resize(mask[y0:y1,x0:x1],(w,h))]*3))
    j={'1':('UNETLoader',dict(unet_name='krea2_turbo_fp8_scaled.safetensors',weight_dtype='default')),'2':('CLIPLoader',dict(clip_name='qwen3vl_4b_fp8_scaled.safetensors',type='krea2',device='default')),'3':('VAELoader',dict(vae_name='wan_2.1_vae.safetensors')),'4':('CLIPTextEncode',dict(text=prompt,clip=['2',0])),'5':('ConditioningZeroOut',dict(conditioning=['4',0])),'10':('LoadImage',dict(image='wa2_c.png')),'12':('LoadImageMask',dict(image='wa2_cm.png',channel='red')),'11':('VAEEncode',dict(pixels=['10',0],vae=['3',0])),'13':('SetLatentNoiseMask',dict(samples=['11',0],mask=['12',0])),'28':('LoraLoaderModelOnly',dict(lora_name='qira/Q1r4V4l3n_krea2_v2_000001500.safetensors',strength_model=lora,model=['1',0])),'7':('KSampler',dict(seed=seed,steps=8,cfg=1,sampler_name='er_sde',scheduler='simple',denoise=dn,model=['28',0],positive=['4',0],negative=['5',0],latent_image=['13',0])),'8':('VAEDecode',dict(samples=['7',0],vae=['3',0])),'20':('SaveImage',dict(images=['8',0],filename_prefix='wa2/s2'))}
    p=call('/prompt',{'prompt':{k:dict(class_type=c,inputs=v) for k,(c,v) in j.items()}})['prompt_id']
    while not (r:=call(f'/history/{p}')): time.sleep(.3)
    assert r[p]['status']['status_str']=='success',r[p]['status'];z=[q for o in r[p]['outputs'].values() for q in o.get('images',[])][0];b=cv2.resize(cv2.imread(str(O/z['subfolder']/z['filename'])),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA);m=mask[y0:y1,x0:x1,None]/255.;o=img.copy();o[y0:y1,x0:x1]=(b*m+img[y0:y1,x0:x1]*(1-m)).round().astype(np.uint8);return o
a=cv2.imread(str(W/'r2_e.png'));H,Wd=a.shape[:2]
# ---- old upright arms: best matching piece of the same fabric (skin and arms never used as source)
lab=cv2.cvtColor(a,cv2.COLOR_BGR2LAB).astype(np.float32);g=lab[...,0];dark=(g<118).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(dark[740:909]);m=np.zeros((H,Wd),np.uint8)
for x0,x1 in ((262,345),(562,645)):
    q=np.zeros_like(dark);q[740:909,x0:x1]=dark[740:909,x0:x1];n,l,st,_=cv2.connectedComponentsWithStats(q);i=max(range(1,n),key=lambda i:st[i,3]);m|=((l==i)*255).astype(np.uint8)
m=cv2.dilate(m,np.ones((19,19),np.uint8));m[909:]=0;skin=cv2.dilate(((lab[...,1]>138)&(g>90)).astype(np.uint8),np.ones((5,5),np.uint8));src0=a.copy();hard=m.copy()
for y in range(736,909,22):
    for x0,x1 in ((250,352),(555,657)):
        b=(slice(y,min(y+22,909)),slice(x0,x1));k=m[b]>0
        if not k.any(): continue
        ys=slice(max(0,y-8),min(y+30,909));xs=slice(x0,x1);ring=(m[ys,xs]==0)&(skin[ys,xs]==0);best=None
        for dy in range(-10,41,2):
            for dx in range(-110,111):
                if abs(dx)<14 or x0+dx<200 or x1+dx>700 or ys.stop+dy>918 or ys.start+dy<700: continue
                S0=lab[ys.start+dy:ys.stop+dy,x0+dx:x1+dx];bad=(m[ys.start+dy:ys.stop+dy,x0+dx:x1+dx]>0)|(skin[ys.start+dy:ys.stop+dy,x0+dx:x1+dx]>0)|(S0[...,0]<140);kk=m[ys,xs]>0
                if (bad&kk).any() or ring.sum()<60: continue
                e=float(np.abs(S0-lab[ys,xs])[ring&~bad].mean())
                if best is None or e<best[0]: best=(e,dy,dx)
        if best is None: continue
        e,dy,dx=best;P=src0[b[0].start+dy:b[0].stop+dy,x0+dx:x1+dx].astype(np.float32);a[b][k]=np.clip(P,0,255).astype(np.uint8)[k];hard[b]=0
rest=((hard>0)&(m>0)).astype(np.uint8)*255;print('fabric rows left for plain fill',int(rest.sum()/255));a=cv2.inpaint(a,rest,5,cv2.INPAINT_TELEA) if rest.any() else a
# soft edges and the light level of the surrounding fabric, no hard patch borders
core=cv2.erode(m,np.ones((7,7),np.uint8));core[900:]=m[900:];al=cv2.GaussianBlur(core.astype(np.float32),(0,0),2.6)[...,None]/255.;out=(1-m/255.)*(skin==0)*(g>140);lf=lambda x,w:cv2.GaussianBlur(x.astype(np.float32)*w[...,None],(0,0),11)/np.maximum(cv2.GaussianBlur(w.astype(np.float32),(0,0),11),1e-3)[...,None]
fl=cv2.bilateralFilter(a,5,18,3).astype(np.float32);lv=lf(src0,out.astype(np.float32))-lf(fl,np.ones((H,Wd),np.float32));fl=np.clip(fl+np.clip(lv,-14,14)*(m[...,None]>0),0,255);a=(fl*al+src0*(1-al)).astype(np.uint8)
# ---- glasses: plain dark lenses
for x0,x1 in ((296,436),(470,606)):
    g=cv2.cvtColor(a[925:1015,x0:x1],cv2.COLOR_BGR2GRAY);k=((g>38)&(g<125)).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(k);c=max(range(1,n),key=lambda i:st[i,4]);k=cv2.morphologyEx((l==c).astype(np.uint8)*255,cv2.MORPH_CLOSE,np.ones((13,13),np.uint8));print('lens px',int((k>0).sum()))
    y=np.linspace(0,1,90)[:,None,None];t=np.array([40,37,37])*(1-y)+np.array([25,23,23])*y
    if V3: xx=np.linspace(0,1,x1-x0)[None,:,None];t=t+np.exp(-((xx*.8+y*.6-(.42 if x0<400 else .40))/.15)**2)*np.clip(.8-y,0,1)*np.array([26,24,22])*(1 if x0<400 else .45)  # one soft window reflection
    m=cv2.GaussianBlur(k,(0,0),1)[...,None]/255.;a[925:1015,x0:x1]=(t*m+a[925:1015,x0:x1]*(1-m)).astype(np.uint8)
# ---- arms: seen from the front they run down and back below the frame
s=4;lay=np.zeros((H*s,Wd*s),np.uint8);hi=lay.copy()
for P in (((294,990),(298,1030),(303,1064),(307,1080)),((603,990),(599,1030),(594,1064),(590,1080))):
    P=np.array(P,float);t=np.linspace(0,1,60);c=np.stack([np.interp(t,[0,.45,.85,1],P[:,i]) for i in (0,1)],1)
    for q,p in enumerate(c): r=4.2-.9*t[q];cv2.circle(lay,tuple((p*s).astype(int)),int(r*s),255,-1);cv2.circle(hi,tuple(((p-[1.6,0])*s).astype(int)),int(.6*s),255,-1)
lay,hi=(cv2.resize(cv2.GaussianBlur(x,(0,0),2),(Wd,H),interpolation=cv2.INTER_AREA)/255. for x in (lay,hi));sh=cv2.GaussianBlur(np.roll(lay,(4,7),(0,1)),(0,0),5)[...,None]
if V3: lay=lay*0;hi=hi*0;sh=sh*0  # photo 3: arms point straight back, hidden behind the front
a=(a*(1-.28*sh));a=a*(1-lay[...,None])+np.array([17,16,17])*lay[...,None];a=np.clip(a+hi[...,None]*lay[...,None]*42,0,255).astype(np.uint8)
# ---- face from the approved master
mb,mL,_=face('/workspace/hf/v2/hairstyle_references/QIRA_V2_hairref_1_original_wavy.png');sb,sL,_=face(W/'r2_e.png');sL=sL*Wd/sb.shape[1]
ix=list(range(36,48))+[27,30,33,4,8,12];A,B=mL[ix],sL[ix];ma,mc=A.mean(0),B.mean(0);U,D,Vt=np.linalg.svd((B-mc).T@(A-ma));R=U@np.diag([1,np.sign(np.linalg.det(U@Vt))])@Vt;k=(D*[1,np.sign(np.linalg.det(U@Vt))]).sum()/((A-ma)**2).sum();M=np.hstack([k*R,(mc-k*R@ma)[:,None]]);sig=.5/k
f=cv2.warpAffine(cv2.GaussianBlur(mb,(0,0),max(.01,sig*.55)),M,(Wd,H),flags=cv2.INTER_AREA);L=(M[:,:2]@mL.T).T+M[:,2];ed=np.hypot(*(L[42:48].mean(0)-L[36:42].mean(0)));print('scale',round(k,3),'eye distance px',round(ed,1),'turn',round(float(np.degrees(np.arctan2(R[1,0],R[0,0]))),2))
top=L[17:27]+[0,-(.17 if V4 else .075 if V3 else .30)*ed];jaw=L[1:16]-(L[1:16]-L[30])*.035;m=np.zeros((H,Wd),np.uint8);cv2.fillConvexPoly(m,cv2.convexHull(np.vstack([jaw,top]).astype(np.int32)),255);w=cv2.GaussianBlur(m,(0,0),.05*ed)[...,None]/255.
if V4:  # both brows from the approved messy-bun picture of the same face, where no hair covers them
    bb,bL,_=face('/workspace/hf/v2/hairstyle_references/QIRA_V2_hairref_4_messy_bun.png');ib=list(range(17,48));A2,B2=bL[ib],L[ib];m2,c2=A2.mean(0),B2.mean(0);U,D,Vt=np.linalg.svd((B2-c2).T@(A2-m2));R2=U@Vt;k2=D.sum()/((A2-m2)**2).sum();M2=np.hstack([k2*R2,(c2-k2*R2@m2)[:,None]]);fb=cv2.warpAffine(bb,M2,(Wd,H),flags=cv2.INTER_AREA);print('brows: scale',round(k2,3),'fit px',round(float(np.abs((M2[:,:2]@A2.T).T+M2[:,2]-B2).mean()),2))
    ey0=L[36:48,1].mean();X=np.arange(Wd)[None];o=np.maximum(np.clip((L[36,0]+.06*ed-X)/(.16*ed),0,1),np.clip((X-L[45,0]+.06*ed)/(.16*ed),0,1));band=np.clip(((ey0-(.15-.33*o)*ed)-np.arange(H)[:,None])/(.09*ed),0,1)[...,None];BROW=(fb,band)  # past the outer eye corners the join lies below the eye
if V3:  # keep the photo's own bangs: thick dark hair of the photo stays on top, the master's hair tips are left out
    d=((cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)<78)*255).astype(np.uint8);E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n));hair=cv2.bitwise_and(cv2.dilate(cv2.morphologyEx(d,cv2.MORPH_OPEN,E(15)),E(9)),d);hair[int(L[36:48,1].mean()+.05*ed):]=0;ey=int(L[36:48,1].mean());hair[ey-int(.17*ed):,int(L[36,0]-.12*ed):int(L[45,0]+.14*ed)]=0
    if V4: cv2.fillPoly(hair,[np.array([[488,433],[506,433],[524,441],[541,453],[541,476],[488,476]]),np.array([[386,429],[373,431],[358,443],[346,454],[346,476],[386,476]])],0)  # the photo's own outer brow ends are not bangs
    w=w*(1-cv2.GaussianBlur(hair,(0,0),1.6)[...,None]/255.)
la,lf=(cv2.cvtColor(x,cv2.COLOR_BGR2LAB).astype(np.float32) for x in (a,f));mm=(m>0).astype(np.float32);bl=lambda x:cv2.GaussianBlur(x*mm[...,None],(0,0),.45*ed)/np.maximum(cv2.GaussianBlur(mm,(0,0),.45*ed),1e-3)[...,None];lf=np.clip(lf+.85*(bl(la)-bl(lf)),0,255).astype(np.uint8);f=cv2.cvtColor(lf,cv2.COLOR_LAB2BGR);
if V4:
    fb,band=BROW;gx=lambda x:cv2.cvtColor(x,cv2.COLOR_BGR2GRAY);sk=lambda x:(cv2.erode((gx(x)>104).astype(np.uint8),np.ones((5,5),np.uint8))*(m>0)).astype(np.float32)
    lw=lambda x,q:cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_BGR2LAB).astype(np.float32)*q[...,None],(0,0),.22*ed)/np.maximum(cv2.GaussianBlur(q,(0,0),.22*ed),1e-3)[...,None]
    tgt=f.copy();up=np.clip(((ey0-.36*ed)-np.arange(H))/(.10*ed),0,1)[:,None,None];tgt=(a*up+f*(1-up)).astype(np.uint8)  # light: eyelids from the placed face, forehead from the photo
    lb=np.clip(cv2.cvtColor(fb,cv2.COLOR_BGR2LAB).astype(np.float32)+np.clip(lw(tgt,sk(tgt))-lw(fb,sk(fb)),-45,45),0,255).astype(np.uint8);f=(cv2.cvtColor(lb,cv2.COLOR_LAB2BGR)*band+f*(1-band)).astype(np.uint8)
p=(f*w+a*(1-w)).astype(np.uint8);
if V3 and not V4:  # leftovers of the master's hair tips above the brows, and the outer end of the brow on the right
    t=np.zeros((H,Wd),np.uint8);cv2.fillPoly(t,[np.array([[487,414],[512,414],[512,424],[500,428],[487,429]]),np.array([[372,416],[389,416],[389,428],[378,431],[372,431]])],255);t=cv2.bitwise_and(t,cv2.dilate(((cv2.cvtColor(p,cv2.COLOR_BGR2GRAY)<105)*255).astype(np.uint8),np.ones((5,5),np.uint8)));q=cv2.inpaint(p,t,4,cv2.INPAINT_TELEA);z=cv2.GaussianBlur(t,(0,0),1.2)[...,None]/255.;p=(q*z+p*(1-z)).astype(np.uint8)
    b=np.zeros((H*4,Wd*4),np.uint8);cv2.polylines(b,[np.array([[503,432],[511,434],[520,440],[528,447]])*4],False,255,26,cv2.LINE_AA);b=cv2.GaussianBlur(cv2.resize(b,(Wd,H),interpolation=cv2.INTER_AREA),(0,0),1.5)[...,None]/255.*.62;p=(p*(1-b)+np.array([52,55,66])*b).astype(np.uint8)
cv2.imwrite(str(W/('start_photo4.png' if V4 else 'start_photo3.png' if V3 else 'start_photo2.png')),p);cv2.imwrite(str(W/'s2_glasses.jpg'),cv2.resize(p[700:1110,150:750],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),[1,92]);print('PHOTO_OK')
if not KREA: sys.exit()
# ---- light Krea pass over the glasses/top repair, then over face and hairline
gm=np.zeros((H,Wd),np.uint8);gm[745:925,235:345]=255;gm[745:925,560:660]=255;gm[1000:1092,278:322]=255;gm[1000:1092,575:620]=255;gm=cv2.GaussianBlur(gm,(0,0),6)
GP="Q1r4V4l3n, a 25-year-old woman in a fitted ivory ribbed short-sleeve top holds black rectangular sunglasses in front of her chest with both hands, fingertips on the hinges, the thin black arms hanging down behind the frame. Close view of hands, dark lenses and fine rib-knit fabric, soft window daylight, natural unretouched photo."
p=krea(p,gm,(176,700,720,1100),1.7,GP,840101,.22)
fm=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3),np.uint8),iterations=int(.14*ed)),(0,0),.06*ed)
FP="Q1r4V4l3n, a 25-year-old woman with hazel-green eyes and dark brown hair in a messy bun with face-framing curtain bangs, wearing an ivory ribbed top. Portrait, facing the camera, calm face with a very slight closed-lip smile. Light natural freckles, visible skin pores, real skin texture. Soft window daylight from the left, plain warm beige plaster wall, natural unretouched photo."
for n,sd,dn in (('s2_a',840201,.2),('s2_b',840202,.3),('s2_c',840203,.4),('s2_d',840204,.5)): cv2.imwrite(str(W/f'{n}.png'),krea(p,fm,(184,90,696,730),1.75,FP,sd,dn))
cv2.imwrite(str(W/'s2_glasses.jpg'),cv2.resize(p[700:1110,150:750],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),[1,92]);print('S2_OK')
