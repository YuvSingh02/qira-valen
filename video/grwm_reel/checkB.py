"""checkB.py cutsB.json OUT.jpg : face distance to the V2 master in every shot of the cut (every 5th picture, two detector sizes), motion per picture, steadiness of the background, large heads"""
import sys,json;A=sys.argv[1:];sys.argv=['x','x']
import cv2,numpy as np,glob;sys.path.insert(0,'/workspace/qira-valen/video/wan_animate2')
from identity import hog,sp,rec,H,face
M=face(next(H.glob('*original_wavy*.png')))[2];C=json.load(open(A[0]));CL={'b_h1','b_s02','b_s05','b_s08','b_s10','b_s13','b_s14','b_s17','b_s18','b_s20'};R=[]
for n,a,k in C:
    F=sorted(glob.glob(f'/workspace/wa2/base/output/{n}/*.png'))[a:a+k];c='_'.join(n.split('_')[:2]) in CL;D=[];I=[cv2.imread(f) for f in F]
    for i in I[::5]:
        q=i[150:760,120:600] if c else i[60:420,170:550];v=None
        for z in ((1.0,1.6) if c else (2.6,1.8)):
            G=cv2.cvtColor(cv2.resize(q,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB);r=hog(G,0)
            if r: d=round(float(np.linalg.norm(np.array(rec.compute_face_descriptor(G,sp(G,max(r,key=lambda t:t.area())),5))-M)),2);v=d if v is None else min(v,d)
        D.append(v)
    g=[cv2.GaussianBlur(x[250:1200,120:600].astype(np.float32),(0,0),2) for x in I];mo=[float(np.abs(p-q).mean()) for p,q in zip(g,g[1:])];tail=np.mean(mo[-12:]);bg=[x[20:200,20:110].mean() for x in I];print(f"{n:9s} {k:3d} face {D} | motion mean {np.mean(mo):.1f} last 0.4 s {tail:.1f} lowest {min(mo):.1f} | background {min(bg):.1f}-{max(bg):.1f}",flush=True)
    for j in (2,k//2,k-3): q=I[j][150:760,120:600] if c else I[j][60:420,220:503];q=cv2.resize(q,(236,300),interpolation=cv2.INTER_AREA if c else cv2.INTER_CUBIC);cv2.putText(q,f'{n[2:]} {j}',(4,16),0,.45,(0,0,255),1);R.append(q)
R+=[R[0]*0]*(-len(R)%12);cv2.imwrite(A[1],np.vstack([np.hstack(R[i:i+12]) for i in range(0,len(R),12)]),[1,92]);print('CHECKB_OK')
