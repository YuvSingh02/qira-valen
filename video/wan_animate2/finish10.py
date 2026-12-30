"""finish10.py FRAMES_DIR OUT_DIR KEYS.json LAYER_DIR FPS : as finish.py, for clips of any length and a turning head (layer10.py layer, times in seconds in KEYS). smooth dark lenses with one soft highlight, and the arms of the glasses from Blender. Everything else keeps its pixels."""
import sys,json,cv2,numpy as np
from pathlib import Path
D,O,K=sys.argv[1:4];LAY=sys.argv[4];FPS=float(sys.argv[5]);import os
n_=len([x for x in os.listdir(D) if x.endswith('.png')]);T3=json.load(open(LAY+'/track3d.json'));n_=min(n_,len(T3));cj=O.rstrip('/')+'_corners.json'
json.dump({k:[T3[k]['hinge'][0],T3[k]['hinge'][1],[T3[k]['hinge'][0][0],T3[k]['hinge'][0][1]+22],[T3[k]['hinge'][1][0],T3[k]['hinge'][1][1]+22]] for k in range(n_)},open(cj,'w'));sys.argv=['x',D,cj]
exec(open(Path(__file__).parent/'track.py').read())
K=json.load(open(K));S=8;Path(O).mkdir(exist_ok=True,parents=True)
def smooth(P,n=14):  # closed Catmull-Rom curve
    P=np.array(P,float);t=np.linspace(0,1,n,endpoint=False)[:,None];R=[np.roll(P,k,0) for k in (1,0,-1,-2)]
    return np.vstack([.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(*R)]).astype(np.float32)
# several hand-marked frames; between two of them both tracks are mixed
KF=sorted(K['frames'],key=lambda q:q['frame']);TR=[]
FN=[q['frame'] for q in KF];E=1
for n,q in enumerate(KF): q['front']=np.array(q['front'],np.float32);T,cc=(run_rim if K.get('rim') else run)(q['front'],q['frame'],FN[n-1] if n else 0,FN[n+1] if n+1<len(KF) else N,*([q['lenses']] if K.get('rim') else []));TR.append((T,cc))
def at(k,key,idx=None):
    f=lambda n:cv2.transform((np.array(KF[n][key] if idx is None else KF[n][key][idx],np.float32))[None],TR[n][0][k][:2].astype(np.float32))[0]
    F=[q['frame'] for q in KF]
    if k<=F[0]: return f(0)
    if k>=F[-1]: return f(len(F)-1)
    n=max(i for i in range(len(F)) if F[i]<=k);w=(k-F[n])/(F[n+1]-F[n]);w=w*w*(3-2*w);return f(n)*(1-w)+f(n+1)*w
def steady(key,idx=None):
    P=np.array([at(k,key,idx) for k in range(N)]);Q=P.copy();Q[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4;return Q
FR=steady('front');HG=steady('hinge');LP=[steady('lenses',0),steady('lenses',1)];K.get('rim') and print('rim fit, lowest per key',[(q['frame'],min(cc.values())) for q,(T,cc) in zip(KF,TR)]);print('weak frames',[(q['frame'],k,c) for q,(T,cc) in zip(KF,TR) for k,c in cc.items() if c<(.55 if K.get('rim') else .88)][:20])
def arm_w(t):  # stretches in which the Blender arms are used: [start, end, fade]
    return float(max([min(1,max(0,(t-a)/d+.0 if a>0 else 1),max(0,(b-t)/d)) for a,b,d in K['arms_s']]+[0]))
iv=lambda n,t:float(np.interp(t,*zip(*K[n]))) if n in K else 1.
rng=np.random.default_rng(5);H,W=g[0].shape;yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
for k in range(N):
    a=I[k].astype(np.float32);lab=cv2.cvtColor(I[k],cv2.COLOR_BGR2LAB).astype(np.float32)
    skin=cv2.GaussianBlur(((lab[...,1]>134)&(lab[...,0]>95)).astype(np.float32),(0,0),.8*Z)
    hg=HG[k].astype(np.float32)
    if LAY and arm_w(k/FPS)>0:
        r=cv2.imread(f'{LAY}/{k:04d}.png',-1).astype(np.float32);al=r[...,3]/255.;rgb=r[...,:3]
        bq=C[k];wq=FR[k].astype(np.float32);hg=HG[k].astype(np.float32)
        out=np.zeros_like(a);ow=np.zeros((H,W),np.float32)
        for side,(i,j) in enumerate(((0,2),(1,3))):  # each arm follows its own hinge
            sc=np.linalg.norm(hg[1]-hg[0])/np.linalg.norm(bq[1]-bq[0]);p=hg[side];M=np.array([[sc,0,p[0]-sc*bq[i][0]],[0,sc,p[1]-sc*bq[i][1]]],np.float32)
            msk=np.zeros((H,W),np.float32);msk[:, :W//2]=1
            if side: msk=1-msk
            aw=cv2.warpAffine(al*msk,M,(W,H));cw=cv2.warpAffine(rgb*msk[...,None],M,(W,H));hs=1 if side==0 else -1;occ=skin*((xx-p[0])*hs<2*Z)*(1 if k/FPS<K['hands_until_s'] else 0);aw=aw*(1-occ);out+=cw*(1-occ[...,None]);ow+=aw
        q=np.zeros((H*4,W*4),np.uint8);cv2.fillConvexPoly(q,cv2.convexHull((wq*4).astype(np.int32)),255);front=cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA)/255.
        ow=np.clip(ow*(1-front),0,1)*arm_w(k/FPS)  # from here on her hands, then her hair, cover the arms

        a=a*(1-ow[...,None])+np.minimum(out,55)*ow[...,None]
    for i in (0,1):
        p=smooth(LP[i][k]);c0,s0=(p.max(0)+p.min(0))/2,p.max(0)-p.min(0)
        x0,y0=np.floor(p.min(0)-6*Z).astype(int);x1,y1=np.ceil(p.max(0)+6*Z).astype(int);q=np.zeros(((y1-y0)*S,(x1-x0)*S),np.uint8);cv2.fillPoly(q,[((p-[x0,y0])*S).astype(np.int32)],255);m=cv2.GaussianBlur(cv2.resize(q,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA).astype(np.float32),(0,0),.7*Z)[...,None]/255.
        b=(slice(y0,y1),slice(x0,x1));r=hg[1]-hg[0];r=r/np.linalg.norm(r);dx,dy=xx[b]-c0[0],yy[b]-c0[1];U=(dx*r[0]+dy*r[1])/s0[0];V=(-dx*r[1]+dy*r[0])/s0[1]
        base=np.stack([27-7*V,25-7*V,25-7*V],-1);amb=cv2.GaussianBlur(I[k][b].astype(np.float32),(0,0),9*Z);amb=np.clip(amb,0,90)*.10
        d=U*.80+V*.60+.17+.10*np.sin((p[:,1].mean()/H*848-420)/120);hl=np.exp(-(d/.13)**2)*np.clip(.62-V*1.0,0,1)*(20 if i==0 else 8)*iv('shine_s',k/FPS);hl=hl[...,None]*np.array([1.06,1.0,.95])
        n=cv2.GaussianBlur(rng.normal(0,1.6*Z,(y1-y0,x1-x0)).astype(np.float32),(0,0),.6*Z)[...,None];new=base+amb+hl+n;mm=m*iv('lens_mix_s',k/FPS);a[b]=a[b]*(1-mm)+new*mm
    cv2.imwrite(f'{O}/f_{k+1:05d}_.png',np.clip(a,0,255).round().astype(np.uint8))
json.dump({'front':FR.round(3).tolist(),'hinge':HG.round(3).tolist(),'lenses':[L.round(3).tolist() for L in LP]},open(O+'/track.json','w'))
def sheet(ks,name):
    Rw=[];ch,cw=int(125*Z),int(240*Z)
    for k in ks:
        k=min(N-1,int(round(k*E)));c=FR[k].mean(0).astype(int);y,x=min(max(c[1]-int(50*Z),0),H-ch),min(max(c[0]-cw//2,0),W-cw)
        for S in (D,O): q=cv2.resize(cv2.imread(f'{S}/f_{k+1:05d}_.png')[y:y+ch,x:x+cw],(480,250),interpolation=cv2.INTER_CUBIC if Z<2 else cv2.INTER_AREA);cv2.putText(q,f'f{k}',(5,20),0,.6,(0,0,255),2);Rw.append(q)
    n=6;cv2.imwrite(name,np.vstack([np.vstack([np.hstack(Rw[i:i+n][0::2]),np.hstack(Rw[i:i+n][1::2])]) for i in range(0,len(Rw),n)]),[1,90])
ts=[t for t in np.arange(0,N/FPS-.02,.28)];P_=[int(t*FPS) for t in ts]
for q in range(0,len(P_),12): sheet(P_[q:q+12],f'{O}/s{q//12}.jpg')
print('FIN_OK',N)
