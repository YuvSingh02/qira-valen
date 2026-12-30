"""Final facial comparison: V2 master, start photo and unobstructed frames, preview 2 above preview 3. Plus proportions as numbers."""
import sys,cv2,numpy as np,json
sys.argv=['x'];from identity import *
F=lambda i,k:W/f'base/output/{i}/f_{k+1:05d}_.png';A,B='preview2_seed830101','preview3_seed830101';M=face(next(H.glob('*original_wavy*.png')));T=[M]+[face(next(H.glob(f'*{n}*.png'))) for n in ('messy_bun','straight','ponytail','wet')];mean={k:np.mean([prop(t[1])[k] for t in T]) for k in prop(M[1])};R={}
def cell(v,t):
    c,_=crop(v[0],v[1]);z=np.full((604,430,3),255,np.uint8);z[44:]=c;cv2.putText(z,t,(8,30),0,.72,(30,30,30),2,16);return z
rows=[]
for nm,sp,i in (('Preview 2','start_photo2.png',A),('Preview 3','start_photo3.png',B)):
    L=[cell(M,'Approved V2 master')];v=face(W/'start'/sp);R[nm]={'start':(round(float(np.linalg.norm(v[2]-M[2])),2),{k:round(100*(x/mean[k]-1),1) for k,x in prop(v[1]).items()})};L.append(cell(v,f"{nm}: start photo"))
    for k in (34,37,40,43):
        v=face(F(i,k))
        if v is None: L.append(np.full((604,430,3),255,np.uint8));continue
        R[nm][k]=(round(float(np.linalg.norm(v[2]-M[2])),2),{q:round(100*(x/mean[q]-1),1) for q,x in prop(v[1]).items()});L.append(cell(v,f"{nm}: {k/24:.1f} s"))
    rows.append(np.hstack(L))
Z=np.vstack(rows)
for q in range(93,50,-3):
    cv2.imwrite(str(W/'review/face_comparison_3.jpg'),Z,[1,q])
    import os
    if os.path.getsize(W/'review/face_comparison_3.jpg')<530000: break
json.dump(R,open(W/'review/face_comparison_3.json','w'),indent=1)
for n,d in R.items():
    for k,(a,p) in d.items(): print(n,k,a,p)
for n,i in (('Preview 2',A),('Preview 3',B)):
    d=[float(np.linalg.norm(v[2]-M[2])) for v in (face(F(i,k)) for k in range(0,45,4)) if v];print(n,'mean before the glasses',round(np.mean(d),3),'frames',len(d))
print('CMP_OK')
