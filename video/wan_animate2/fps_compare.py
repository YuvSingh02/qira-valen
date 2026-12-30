"""fps_compare.py NATIVE60 RIFE60 BLENDER60.mp4 WRISTS.json OUT_PREFIX : same movement, same moments. Native 60 against 30 -> 60 (RIFE)."""
import cv2,json,sys,numpy as np
A,B,DRV,WR,O=sys.argv[1:6];T0=float(sys.argv[6]) if len(sys.argv)>6 else 4.2;cv2.setNumThreads(4);W=json.load(open(WR));N=len(W);rd=lambda d:[cv2.imread(f'{d}/f_{k+1:05d}_.png') for k in range(N)];a=rd(A);b=rd(B);b=[x if x is not None else b[k-1] for k,x in enumerate(b)];c=cv2.VideoCapture(DRV);d=[]
while (r:=c.read())[0]: d.append(r[1])
dis=cv2.DISOpticalFlow_create(2);G=lambda L:[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in L];h,w=a[0].shape[:2]
def box(k,s,r=62): x,y=W[max(0,min(N-1,k))][s];return max(0,int(x-r)),max(0,int(y-r)),min(w,int(x+r)),min(h,int(y+r))
R={}
for n,L in (('native 60',a),('interpolated 60',b),('blender 60',d)):
    g=G(L);sp=[];sh=[];un=[];yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    for k in range(len(g)-1):
        f=dis.calc(g[k],g[k+1],None);v=[]
        for s in (0,1):
            x0,y0,x1,y1=box(k-(0 if n[0]=='b' and n[1]=='l' else 4),s)
            if x1-x0<40 or y1-y0<40: continue
            m=np.linalg.norm(f[y0:y1,x0:x1],axis=2);v.append(np.percentile(m,85))
        sp.append(np.mean(v) if v else 0.)
    for k in range(1,len(g)-1):
        v=[];z=[]
        for s in (0,1):
            x0,y0,x1,y1=box(k-(0 if n[:2]=='bl' else 4),s)
            if x1-x0<40 or y1-y0<40: continue
            v.append(cv2.Laplacian(g[k][y0:y1,x0:x1],cv2.CV_32F).var())
        sh.append(np.mean(v) if v else np.nan)
    sp=np.array(sp);sh=np.array(sh);E=84 if N>100 else 50;i=slice(6,E);R[n]=sp;alt=np.nanmean(sh[6:E:2]),np.nanmean(sh[7:E:2]);j=np.abs(np.diff(sp[i]));print(f'{n:16s} hand speed px/frame mean {sp[i].mean():.2f} max {sp[i].max():.2f} | unevenness between neighbours {j.mean()/sp[i].mean():.3f} | hand sharpness {np.nanmean(sh[i]):.0f} | sharpness even/odd {alt[0]:.0f}/{alt[1]:.0f} ratio {min(alt)/max(alt):.2f}')
for n in ('native 60','interpolated 60'): print(n,'speed curve against Blender',round(max(float(np.corrcoef(R[n][10:E-4],np.roll(R['blender 60'],L)[10:E-4])[0,1]) for L in range(0,9)),3))
ks=[30,43,49,55,61,67] if N>100 else [6,11,16,21,26,31];C=[]
for k in ks:
    col=[]
    for n,L in (('native',a),('interp.',b),('Blender',d)):
        x0,y0,x1,y1=box(k-(0 if n=='Blender' else 4),0,70);q=np.full((280,280,3),200,np.uint8);t=cv2.resize(L[k][y0:y1,x0:x1],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);q[:t.shape[0],:t.shape[1]]=t[:280,:280];cv2.putText(q,f'{n} {k/60+T0:.2f}s',(5,20),0,.55,(0,0,255),2);col.append(q)
    C.append(np.vstack(col))
cv2.imwrite(O+'_hands.jpg',np.hstack(C),[1,90]);print('FPS_OK')
