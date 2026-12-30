"""Final facial comparison: V2 master, start photo and unobstructed frames, preview 1 above preview 2. Plus proportions as numbers."""
import sys,cv2,numpy as np,json
sys.argv=['x'];from identity import *
F=lambda i,k:W/f'base/output/{i}/f_{k+1:05d}_.png';A,B='preview1_seed830101','preview2_seed830101';M=face(next(H.glob('*original_wavy*.png')));T=[M]+[face(next(H.glob(f'*{n}*.png'))) for n in ('messy_bun','straight','ponytail','wet')];mean={k:np.mean([prop(t[1])[k] for t in T]) for k in prop(M[1])};R={}
def cell(v,t):
    c,_=crop(v[0],v[1]);z=np.full((604,430,3),255,np.uint8);z[44:]=c;cv2.putText(z,t,(8,30),0,.72,(30,30,30),2,16);return z
rows=[]
for nm,sp,i in (('Preview 1','start_photo.png',A),('Preview 2','start_photo2.png',B)):
    L=[cell(M,'Approved V2 master')];v=face(W/'start'/sp);R[nm]={'start':(round(float(np.linalg.norm(v[2]-M[2])),2),{k:round(100*(x/mean[k]-1),1) for k,x in prop(v[1]).items()})};L.append(cell(v,f"{nm}: start photo"))
    for k in (34,37,40,43):
        v=face(F(i,k))
        if v is None: L.append(np.full((604,430,3),255,np.uint8));continue
        R[nm][k]=(round(float(np.linalg.norm(v[2]-M[2])),2),{q:round(100*(x/mean[q]-1),1) for q,x in prop(v[1]).items()});L.append(cell(v,f"{nm}: {k/24:.1f} s"))
    rows.append(np.hstack(L))
Z=np.vstack(rows)
for q in range(93,50,-3):
    cv2.imwrite(str(W/'review/face_comparison.jpg'),Z,[1,q])
    import os
    if os.path.getsize(W/'review/face_comparison.jpg')<530000: break
json.dump(R,open(W/'review/face_comparison.json','w'),indent=1)
for n,d in R.items():
    for k,(a,p) in d.items(): print(n,k,a,p)
print('CMP_OK')
