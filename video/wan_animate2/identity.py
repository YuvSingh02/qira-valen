"""Where does the face drift? identity.py OUT NAME=FILE|ID:FRAME ... ; every face is moved, turned and scaled evenly only. Prints distance to the V2 master and to the approved bun picture, and facial proportions (units: eye-to-eye distance)."""
import sys,json,cv2,dlib,numpy as np
from pathlib import Path
R=Path('/workspace/qira-valen');exec((R/'scripts/insta_v2/faces.py').read_text().split("\ndef face(p):")[0]);H=Path('/workspace/hf/v2/hairstyle_references');W=Path('/workspace/wa2')
def face(p):
    a=cv2.imread(str(p));s=1 if max(a.shape)>=1200 else 2;b=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);k=1 if max(b.shape)<=2200 else 2200/max(b.shape);b=cv2.resize(b,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) if k<1 else b
    g=cv2.cvtColor(b,cv2.COLOR_BGR2RGB);r=hog(g,0) or hog(g,1)
    if not r: return None
    q=sp(g,max(r,key=lambda q:q.area()));L=np.array([(t.x,t.y) for t in q.parts()],float);return b,L,np.array(rec.compute_face_descriptor(g,q,5))
def crop(b,L,w=430,h=560,ed=118):
    l,r=L[36:42].mean(0),L[42:48].mean(0);d=r-l;z=ed/np.hypot(*d);t=np.arctan2(d[1],d[0]);c,n=np.cos(-t)*z,np.sin(-t)*z;A=np.array([[c,-n,0],[n,c,0]]);A[:,2]=np.array([w/2,h*.44])-A[:,:2]@((l+r)/2);return cv2.warpAffine(b,A,(w,h),flags=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC,borderValue=(235,)*3),(A[:,:2]@L.T).T+A[:,2]
def prop(L):
    l,r=L[36:42].mean(0),L[42:48].mean(0);u=np.hypot(*(r-l));D=lambda i,j:float(np.hypot(*(L[i]-L[j]))/u);m=(l+r)/2;dn=(L[8]-m)/np.hypot(*(L[8]-m));V=lambda i:float((L[i]-m)@dn/u)
    return dict(cheek_width=D(1,15),jaw_width=D(4,12),chin_width=D(6,10),eye_width=(D(36,39)+D(42,45))/2,nose_width=D(31,35),nose_len=V(33),mouth_width=D(48,54),lip_height=D(51,57),mouth_pos=V(66),chin_pos=V(8),brow_gap=-(V(19)+V(24))/2)
if __name__=='__main__':
    ref={k:face(next(H.glob(f'*{n}*.png'))) for k,n in (('MASTER wavy','original_wavy'),('MASTER bun','messy_bun'),('MASTER straight','straight'),('MASTER ponytail','ponytail'),('MASTER wet','wet'))};E={k:v[2] for k,v in ref.items()};T=[(k,v) for k,v in ref.items()]
    for x in sys.argv[2:]:
        n,f=x.split('=',1);T.append((n,face(f)))
    P={n:prop(v[1]) for n,v in T if v};M={k:np.mean([P[n][k] for n in ref]) for k in P['MASTER bun']};S={k:max(.012,np.std([P[n][k] for n in ref])) for k in M};C=[]
    print('%-16s wavy bun  '%'',' '.join('%11s'%k for k in M));print('%-26s'%'5 masters mean',' '.join('%11.3f'%M[k] for k in M))
    for n,v in T:
        if v is None: print(n,'no face');continue
        a,b=(float(np.linalg.norm(v[2]-E[k])) for k in ('MASTER wavy','MASTER bun'));print('%-16s %.2f %.2f  '%(n,a,b),' '.join('%+10.1f%%'%(100*(P[n][k]/M[k]-1)) for k in M))
        if n in ('MASTER straight','MASTER ponytail','MASTER wet'): continue
        c,_=crop(v[0],v[1]);cv2.putText(c,n+('' if n=='MASTER wavy' else f' {a:.2f}'),(6,24),0,.7,(255,255,255),4,16);cv2.putText(c,n+('' if n=='MASTER wavy' else f' {a:.2f}'),(6,24),0,.7,(0,0,200),2,16);C.append(c)
    n=5 if len(C)>4 else len(C);C+=[np.full_like(C[0],255)]*(-len(C)%n);Z=np.vstack([np.hstack(C[i:i+n]) for i in range(0,len(C),n)]);cv2.imwrite(sys.argv[1],Z,[1,92]);print('ID_OK')
