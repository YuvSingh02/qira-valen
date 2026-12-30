"""shot_check.py ID,ID OUT.jpg : eight pictures of every shot plus face distance to the V2 master (every 6th picture)"""
import sys;A=sys.argv[1:];sys.argv=['x','x']
import cv2,numpy as np,glob;sys.path.insert(0,'/workspace/qira-valen/video/wan_animate2')
from identity import hog,sp,rec,H,face
M=face(next(H.glob('*original_wavy*.png')))[2];R=[]
for n in A[0].split(','):
    F=sorted(glob.glob(f'/workspace/wa2/base/output/{n}/*.png'));
    if not F: continue
    D=[]
    for f in F[::6]:
        a=cv2.imread(f);h,w=a.shape[:2];z=2. if w<500 else 3.2;c=a[:int(.5*h),int(.15*w):int(.85*w)] if w<500 else a[:int(.36*h),int(.2*w):int(.8*w)];G=cv2.cvtColor(cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB);q=hog(G,0);D.append(round(float(np.linalg.norm(np.array(rec.compute_face_descriptor(G,sp(G,max(q,key=lambda t:t.area())),5))-M)),2) if q else None)
    print(n,len(F),'face',D,flush=True);r=[]
    for j in np.linspace(0,len(F)-1,8).astype(int): t=cv2.resize(cv2.imread(F[j]),(300,532),interpolation=cv2.INTER_AREA);cv2.putText(t,f'{n[2:]} {j}',(5,22),0,.65,(0,0,255),2);r.append(t)
    R.append(np.hstack(r))
cv2.imwrite(A[1],np.vstack(R),[1,90]);print('CHECK_OK')
