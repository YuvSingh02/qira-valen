"""empty terrace from the pictures of the turn test: every point is taken from pictures where she does not cover it; only the core that is never visible is left for Krea"""
import cv2,numpy as np,json,glob
P='/workspace/wa2/grwm/';p=cv2.imread(P+'start/p_a.png');h,w=p.shape[:2];F=sorted(glob.glob('/workspace/sg/al/*.png'));ks=[int(f[-7:-4]) for f in F];al={k:cv2.imread(f,-1)[...,3]>30 for k,f in zip(ks,F)}
el=lambda n:cv2.getStructuringElement(2,(n,n));X=[];M=[]
for k in ks:
    a=np.zeros((768,432),bool)
    for j in (k-6,k-3,k,k+3):
        if j in al: a|=al[j]
    a=cv2.dilate(a.astype(np.uint8),el(27));a[600:,:]=cv2.dilate(a,el(45))[600:,:];i=cv2.imread(f'/workspace/wa2/base/output/w_turn/f_{k:05d}_.png');X.append(cv2.resize(i,(w,h),interpolation=cv2.INTER_CUBIC));M.append(cv2.resize(a,(w,h),interpolation=0)>0)
X=np.array(X,np.float32);M=np.array(M);X[M]=np.nan;n=(~M).sum(0);import warnings;warnings.simplefilter('ignore');med=np.nanmedian(X,0);seen=n>=3
z=cv2.dilate(cv2.resize(al[1].astype(np.uint8),(w,h),interpolation=0),el(61)).astype(bool)|(~seen);out=p.astype(np.float32).copy()
k=cv2.GaussianBlur(z.astype(np.float32),(0,0),5)[...,None];md=np.where(np.isnan(med),0,med);
g=(~z)&seen;gain=np.array([p[g][:,c].mean()/md[g][:,c].mean() for c in range(3)]);print('gain',gain,'never seen',(~seen).mean());md=np.clip(md*gain,0,255);out=np.where(k>0,p*(1-k)+md*k,p);core=(~seen).astype(np.uint8)*255;core=cv2.dilate(core,el(15))
o=out.clip(0,255).astype(np.uint8);init=o.copy();y0=int(.46*h)
for y in range(h):  # every row of the core: straight blend of what stands left and right, with the texture of the left side
    x=np.where(core[y]>0)[0]
    if len(x)==0: continue
    a,b=x[0]-1,x[-1]+1;L=b-a;src=np.clip(np.arange(a-L,a),0,w-1);t=np.linspace(0,1,L)[:,None];lf=init[y,src[::-1]].astype(float);rt=init[y,np.clip(np.arange(b+L,b,-1),0,w-1)].astype(float);init[y,a:b]=(lf*(1-t)+rt*t).astype(np.uint8)
cv2.imwrite(P+'plate_core.png',core);cv2.imwrite(P+'plate_init.png',init);cv2.imwrite(P+'review/pm.jpg',np.hstack([cv2.resize(i,(432,768)) for i in (o,cv2.merge([core]*3),init)]))
J=json.load(open(P+'plate.json'))[0];J.update(id='plate2',mask=P+'plate_core.png',base=P+'plate_init.png',denoise=.8,seeds=[11,12,13,14]);json.dump([J],open(P+'plate2.json','w'))
