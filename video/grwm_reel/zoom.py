"""zoom.py OUT cuts.json : head of every shot at the start, middle and end, large"""
import cv2,numpy as np,json,sys,glob
C=json.load(open(sys.argv[2]));R=[]
for n,a,k in C:
    F=sorted(glob.glob(f'/workspace/wa2/base/output/{n}/*.png'))
    if len(F)<a+k: continue
    for j in (a+2,a+k//2,a+k-3):
        i=cv2.imread(F[j]);h,w=i.shape[:2];c=i[int(.10*h):int(.48*h),int(.17*w):int(.83*w)] if w<500 else i[int(.05*h):int(.27*h),int(.30*w):int(.70*w)];c=cv2.resize(c,(300,int(300*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_CUBIC)[:300];c=cv2.copyMakeBorder(c,0,300-c.shape[0],0,0,0);cv2.putText(c,f'{n[2:]} {j}',(5,20),0,.55,(0,0,255),2);R.append(c)
n=9;R+=[R[0]*0]*(-len(R)%n);cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[j:j+n]) for j in range(0,len(R),n)]),[1,92]);print('ZOOM_OK')
