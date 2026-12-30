"""rife_check.py FRAMES30 FRAMES60 OUT_PREFIX : are the originals untouched, do the new pictures lie between their neighbours, where are they weakest. Sheet of the worst places and of the fastest hands."""
import cv2,sys,numpy as np
A,B,O=sys.argv[1:];cv2.setNumThreads(4);r=lambda d,k:cv2.imread(f'{d}/f_{k+1:05d}_.png');N=300;dif=[];soft=[];ghost=[]
for k in range(N-1):
    a,b,m=r(A,k),r(A,k+1),r(B,2*k+1)
    if k%25==0: dif.append(int(np.abs(a.astype(int)-r(B,2*k)).max()))
    g=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32) for x in (a,m,b)];L=[cv2.Laplacian(x,cv2.CV_32F).var() for x in g];soft.append(L[1]/((L[0]+L[2])/2))
    lo,hi=np.minimum(g[0],g[2]),np.maximum(g[0],g[2]);q=cv2.GaussianBlur(np.maximum(lo-g[1],g[1]-hi).clip(0),(0,0),3);ghost.append(float(np.percentile(q,99.9)))
soft,ghost=np.array(soft),np.array(ghost);print('originals: largest pixel difference',max(dif),'| sharpness of new pictures against neighbours: mean',soft.mean().round(3),'lowest',soft.min().round(3),'at',round((soft.argmin()+.5)/30,2),'s | outside the range of the neighbours: median',np.median(ghost).round(2),'highest',ghost.max().round(2),'at',[round((int(i)+.5)/30,2) for i in np.argsort(-ghost)[:6]],'s')
def sheet(ks,n):
    R=[]
    for k in ks: R.append(np.hstack([cv2.putText(cv2.resize(r(d,q)[:,:],(300,533),interpolation=cv2.INTER_AREA),f'{t} {(k+o)/30:.3f}s',(5,20),0,.55,(0,0,255),2) for d,q,t,o in ((A,k,'30',0),(B,2*k+1,'new',.5),(A,k+1,'30',1))]))
    cv2.imwrite(n,np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]),[1,90])
w=[]
for i in np.argsort(-ghost):
    if all(abs(i-j)>8 for j in w): w.append(int(i))
    if len(w)==4: break
sheet(w,O+'_worst.jpg');sheet([150,154,158,162],O+'_fast.jpg');print('RIFE_CHECK_OK')
