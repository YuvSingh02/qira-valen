"""pick.py ID,ID OUT.jpg : all start photos of these shots with face distance to the V2 master"""
import sys;A=sys.argv[1:];sys.argv=['x','x']
import cv2,numpy as np,glob;sys.path.insert(0,'/workspace/qira-valen/video/wan_animate2');sys.path.insert(0,'/workspace/qira-valen/video/grwm_reel')
from identity import hog,sp,rec,H,face
M=face(next(H.glob('*original_wavy*.png')))[2];R=[]
for i in A[0].split(','):
    r=[]
    for f in sorted(glob.glob(f'/workspace/wa2/grwm/refsB_p/{i}_*.png')):
        a=cv2.imread(f);h,w=a.shape[:2];c=a[:int(.5*h),int(.15*w):int(.85*w)];z=1. if i in('h1','s02','s05','s08','s10','s13','s14','s17','s18','s20') else 2.;G=cv2.cvtColor(cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB);q=hog(G,0);d=None
        if q: s=sp(G,max(q,key=lambda t:t.area()));d=round(float(np.linalg.norm(np.array(rec.compute_face_descriptor(G,s,5))-M)),2)
        t=cv2.resize(a,(400,711),interpolation=cv2.INTER_AREA);cv2.putText(t,f'{f.split("/")[-1][:-4]} {d}',(6,24),0,.7,(0,0,255),2);r.append(t)
    R+=r
n=6;R+=[np.zeros_like(R[0])]*(-len(R)%n);cv2.imwrite(A[1],np.vstack([np.hstack(R[j:j+n]) for j in range(0,len(R),n)]),[1,90]);print('PICK_OK')
