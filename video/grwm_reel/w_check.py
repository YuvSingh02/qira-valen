"""w_check.py FRAMES DRIVER.json OUT_PREFIX [LAG] : full-body preview. Face distance over time, planted boots (do they slide), light, sheets of the body, the face and the boots."""
import sys,json;AR=sys.argv[1:];sys.argv=['x','x']
import cv2,numpy as np,os;sys.path.insert(0,'/workspace/qira-valen/video/wan_animate2')
from identity import hog,sp,rec,H,face
cv2.setNumThreads(4);D,J,O=AR[0],json.load(open(AR[1])),AR[2];LAG=int(AR[3]) if len(AR)>3 else 2;F=J['frames'];N=min(len(F),len([x for x in os.listdir(D) if x.endswith('.png')]));I=[cv2.imread(f'{D}/f_{k+1:05d}_.png') for k in range(N)];g=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in I];h,w=g[0].shape;S=w/576;cm=100/(J['px_per_m']*S)
bg=np.array([np.r_[x[:int(.10*h),:int(.2*w)].ravel(),x[int(.05*h):int(.3*h),:int(.1*w)].ravel()].mean() for x in g]);print('frames',N,'background light',bg.min().round(1),'to',bg.max().round(1))
print('boots (cm that the sole moves while it should stand still):')
for s in 'LR':
    for a,b in J['plants'][s]:
        a,b=a+LAG+1,min(b+LAG-1,N-1)
        if b-a<4: continue
        x,y=np.mean([F[k]['toe' ][s and 0] if 0 else F[k][s]['toe'] for k in (a,)],0)*S;X0,X1,Y0,Y1=int(max(0,x-38*S)),int(min(w,x+38*S)),int(max(0,y-26*S)),int(min(h,y+26*S));t=g[a][Y0:Y1,X0:X1];m=int(26*S);r=[]
        for k in range(a,b+1):
            q=g[k][max(0,Y0-m):Y1+m,max(0,X0-m):X1+m];R=cv2.matchTemplate(q,t,cv2.TM_CCOEFF_NORMED);_,c,_,p=cv2.minMaxLoc(R);r.append((p[0]-min(X0,m),p[1]-min(Y0,m),c))
        r=np.array(r);d=np.hypot(r[:,0],r[:,1])*cm;print(f'  {s} frames {a}-{b}: largest {d.max():.1f} cm, at the end {d[-1]:.1f} cm, match {r[:,2].min():.2f}')
M=face(next(H.glob('*original_wavy*.png')))[2];L=[];C=[]
for k in range(0,N,4):
    c=I[k][int(.03*h):int(.34*h),int(.22*w):int(.78*w)];z=3.2/S;b=cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC);G=cv2.cvtColor(b,cv2.COLOR_BGR2RGB);r=hog(G,0);v=None
    if r: q=sp(G,max(r,key=lambda q:q.area()));v=round(float(np.linalg.norm(np.array(rec.compute_face_descriptor(G,q,5))-M)),2)
    L.append((round(k/30,2),v));y,x=int(.045*h),int(.26*w);f=cv2.resize(I[k][y:y+int(.22*h),x:x+int(.48*w)],(330,269),interpolation=cv2.INTER_CUBIC);cv2.putText(f,f'{k/30:.2f}s {"" if v is None else v}',(5,20),0,.6,(0,0,255),2);C.append(f)
print('face distance to the V2 master (None = turned away or not found)',L)
grid=lambda c,n,f:(c.extend([np.zeros_like(c[0])]*(-len(c)%n)),cv2.imwrite(f,np.vstack([np.hstack(c[i:i+n]) for i in range(0,len(c),n)]),[1,91]))
grid(C,7,O+'_face.jpg');B=[];K=[]
for k in np.linspace(0,N-1,16).astype(int): q=cv2.resize(I[k],(288,512),interpolation=cv2.INTER_AREA);cv2.putText(q,f'{k/30:.2f}',(5,20),0,.6,(0,0,255),2);B.append(q)
grid(B,8,O+'_body.jpg')
for k in range(0,N,max(1,N//20)): q=cv2.resize(I[k][int(.76*h):int(.97*h),int(.25*w):int(.78*w)],(420,296),interpolation=cv2.INTER_CUBIC);cv2.putText(q,f'{k/30:.2f}',(5,20),0,.6,(0,0,255),2);K.append(q)
grid(K,5,O+'_boots.jpg');print('W_CHECK_OK')
