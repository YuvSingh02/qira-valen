"""face_place.py SOURCE.png DEST.png OUT.png : the approved face (start photo of the finished video) on a full-body photo: moved, turned and evenly scaled only, light adapted, own hair, earmuffs and neck of the photo kept. Prints the distance to the V2 master before and after."""
import sys;AR=sys.argv[1:];sys.argv=['x','x']
import cv2,numpy as np,dlib;sys.path.insert(0,'/workspace/qira-valen/video/wan_animate2')
from identity import hog,sp,rec,H,face
def lm(a,box=None):
    h,w=a.shape[:2];x0,y0,x1,y1=box or (int(.2*w),0,int(.8*w),int(.42*h));s=1400/(y1-y0) if y1-y0<900 else 1;c=cv2.resize(a[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);g=cv2.cvtColor(c,cv2.COLOR_BGR2RGB);r=hog(g,0) or hog(g,1)
    if not r: return None
    q=sp(g,max(r,key=lambda q:q.area()));return np.array([(t.x/s+x0,t.y/s+y0) for t in q.parts()],np.float32),np.array(rec.compute_face_descriptor(g,q,5))
S,D=cv2.imread(AR[0]),cv2.imread(AR[1]);a,b=lm(S),lm(D);M=face(next(H.glob('*original_wavy*.png')))[2];d=lambda v:round(float(np.linalg.norm(v-M)),2);print('distance: source',d(a[1]),'photo before',d(b[1]))
idx=list(range(1,16))+list(range(27,68));A,_=cv2.estimateAffinePartial2D(a[0][idx],b[0][idx],method=cv2.LMEDS);k=float(np.hypot(A[0,0],A[1,0]));print('scale',round(k,3),'turn',round(float(np.degrees(np.arctan2(A[1,0],A[0,0]))),1),'fit px',np.abs(cv2.transform(a[0][None],A)[0]-b[0]).mean().round(2))
h,w=D.shape[:2];T=cv2.warpAffine(cv2.GaussianBlur(S,(0,0),max(.01,.42*(1/k-1))),A,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);L=cv2.transform(a[0][None],A)[0];e=np.linalg.norm(L[36:42].mean(0)-L[42:48].mean(0));up=np.array([0,-1.])*e
P=np.vstack([L[2:15]+(L[30]-L[2:15])*.07,(L[17:27]-np.array([0,.24*e]))[::-1]]).astype(np.float32);m=np.zeros((h,w),np.float32);cv2.fillConvexPoly(m,cv2.convexHull(P).astype(np.int32),1.);m=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))),(0,0),.075*e)[...,None]
hard=(m[...,0]>.5).astype(np.float32)[...,None];s=.45*e;lo=lambda x:cv2.GaussianBlur(x.astype(np.float32)*hard,(0,0),s)/(cv2.GaussianBlur(hard,(0,0),s)[...,None]+1e-3);t=np.clip(T.astype(np.float32)*np.clip((lo(D)+4)/(lo(T)+4),.6,1.6),0,255)
O=(D*(1-m)+t*m).round().astype(np.uint8);cv2.imwrite(AR[2],O);c=lm(O);print('photo after',d(c[1]) if c else None);x,y=L[30].astype(int);r=int(2.3*e);z=lambda i:cv2.resize(i[max(0,y-r):y+r,max(0,x-r):x+r],(560,560),interpolation=cv2.INTER_CUBIC);cv2.imwrite(AR[2].replace('.png','_face.jpg'),np.hstack([z(D),z(O)]));print('PLACE_OK')
