"""finish.py FRAMES_DIR OUT_DIR KEYS.json LAYER_DIR : smooth dark lenses with one soft highlight, and the arms of the glasses from Blender. Everything else keeps its pixels."""
import sys,json,cv2,numpy as np
from pathlib import Path
D,O,K=sys.argv[1:4];LAY=sys.argv[4];sys.argv=['x',D,LAY+'/corners.json']
exec(open(Path(__file__).parent/'track.py').read())
K=json.load(open(K));S=8;Path(O).mkdir(exist_ok=True,parents=True)
def smooth(P,n=14):  # closed Catmull-Rom curve
    P=np.array(P,float);t=np.linspace(0,1,n,endpoint=False)[:,None];R=[np.roll(P,k,0) for k in (1,0,-1,-2)]
    return np.vstack([.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(*R)]).astype(np.float32)
# several hand-marked frames; between two of them both tracks are mixed
KF=sorted(K['frames'],key=lambda q:q['frame']);TR=[]
for q in KF: q['front']=np.array(q['front'],np.float32);T,cc=run(q['front'],q['frame']);TR.append((T,cc))
def at(k,key,idx=None):
    f=lambda n:cv2.transform((np.array(KF[n][key] if idx is None else KF[n][key][idx],np.float32))[None],TR[n][0][k][:2].astype(np.float32))[0]
    F=[q['frame'] for q in KF]
    if k<=F[0]: return f(0)
    if k>=F[-1]: return f(len(F)-1)
    n=max(i for i in range(len(F)) if F[i]<=k);w=(k-F[n])/(F[n+1]-F[n]);w=w*w*(3-2*w);return f(n)*(1-w)+f(n+1)*w
def steady(key,idx=None):
    P=np.array([at(k,key,idx) for k in range(120)]);Q=P.copy();Q[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4;return Q
FR=steady('front');HG=steady('hinge');LP=[steady('lenses',0),steady('lenses',1)];print('weak frames',[(q['frame'],k,c) for q,(T,cc) in zip(KF,TR) for k,c in cc.items() if c<.88][:8])
rng=np.random.default_rng(5);H,W=g[0].shape;yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
for k in range(120):
    a=I[k].astype(np.float32);lab=cv2.cvtColor(I[k],cv2.COLOR_BGR2LAB).astype(np.float32)
    skin=cv2.GaussianBlur(((lab[...,1]>134)&(lab[...,0]>95)).astype(np.float32),(0,0),.8)
    if LAY:
        r=cv2.imread(f'{LAY}/{k:03d}.png',-1).astype(np.float32);al=r[...,3]/255.;rgb=r[...,:3]
        bq=C[k];wq=FR[k].astype(np.float32);hg=HG[k].astype(np.float32)
        out=np.zeros_like(a);ow=np.zeros((H,W),np.float32)
        for side,(i,j) in enumerate(((0,2),(1,3))):  # each arm follows its own hinge
            sc=np.linalg.norm(hg[1]-hg[0])/np.linalg.norm(bq[1]-bq[0]);p=hg[side];M=np.array([[sc,0,p[0]-sc*bq[i][0]],[0,sc,p[1]-sc*bq[i][1]]],np.float32)
            msk=np.zeros((H,W),np.float32);msk[:, :240]=1
            if side: msk=1-msk
            aw=cv2.warpAffine(al*msk,M,(W,H));cw=cv2.warpAffine(rgb*msk[...,None],M,(W,H));hs=1 if side==0 else -1;occ=skin*((xx-p[0])*hs<2)*(1 if k<K['hands_until'] else 0);aw=aw*(1-occ);out+=cw*(1-occ[...,None]);ow+=aw
        q=np.zeros((H*4,W*4),np.uint8);cv2.fillConvexPoly(q,cv2.convexHull((wq*4).astype(np.int32)),255);front=cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA)/255.
        ow=np.clip(ow*(1-front),0,1)*float(np.clip((64-k)/6,0,1))  # from here on her hands, then her hair, cover the arms

        a=a*(1-ow[...,None])+np.minimum(out,55)*ow[...,None]
    for i in (0,1):
        p=smooth(LP[i][k]);c0,s0=(p.max(0)+p.min(0))/2,p.max(0)-p.min(0)
        x0,y0=np.floor(p.min(0)-6).astype(int);x1,y1=np.ceil(p.max(0)+6).astype(int);q=np.zeros(((y1-y0)*S,(x1-x0)*S),np.uint8);cv2.fillPoly(q,[((p-[x0,y0])*S).astype(np.int32)],255);m=cv2.GaussianBlur(cv2.resize(q,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA).astype(np.float32),(0,0),.7)[...,None]/255.
        b=(slice(y0,y1),slice(x0,x1));r=hg[1]-hg[0];r=r/np.linalg.norm(r);dx,dy=xx[b]-c0[0],yy[b]-c0[1];U=(dx*r[0]+dy*r[1])/s0[0];V=(-dx*r[1]+dy*r[0])/s0[1]
        base=np.stack([27-7*V,25-7*V,25-7*V],-1);amb=cv2.GaussianBlur(I[k][b].astype(np.float32),(0,0),9);amb=np.clip(amb,0,90)*.10
        d=U*.80+V*.60+.17+.10*np.sin((p[:,1].mean()-420)/120);hl=np.exp(-(d/.13)**2)*np.clip(.62-V*1.0,0,1)*(20 if i==0 else 8);hl=hl[...,None]*np.array([1.06,1.0,.95])
        n=cv2.GaussianBlur(rng.normal(0,1.6,(y1-y0,x1-x0)).astype(np.float32),(0,0),.6)[...,None];new=base+amb+hl+n;mm=m;a[b]=a[b]*(1-mm)+new*mm
    cv2.imwrite(f'{O}/f_{k+1:05d}_.png',np.clip(a,0,255).round().astype(np.uint8))
json.dump({k:FR[k].round(2).tolist() for k in range(120)},open(O+'/track.json','w'))
def sheet(ks,name,z=2.):
    Rw=[]
    for k in ks:
        c=FR[k].mean(0).astype(int);y,x=min(max(c[1]-50,0),H-125),min(max(c[0]-120,0),W-240)
        for S in (D,O): q=cv2.resize(cv2.imread(f'{S}/f_{k+1:05d}_.png')[y:y+125,x:x+240],None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC);cv2.putText(q,f'f{k}',(5,20),0,.6,(0,0,255),2);Rw.append(q)
    n=6;cv2.imwrite(name,np.vstack([np.vstack([np.hstack(Rw[i:i+n][0::2]+[]),np.hstack(Rw[i:i+n][1::2])]) for i in range(0,len(Rw),n)]),[1,90])
sheet((1,14,28,34,40,46),O+'/s0.jpg');sheet((50,54,58,64,70,76),O+'/s1.jpg');sheet((82,90,98,106,112,119),O+'/s2.jpg');print('FIN_OK')
