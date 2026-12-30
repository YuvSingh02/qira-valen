"""check10.py FRAMES FPS OUT_PREFIX JOINS(sec,sec..) TRACK_DIR : long clip. Joins between sections, brightness, face over time, sheets of face and hands."""
import sys,json;AR=sys.argv[1:];sys.argv=['x']
import cv2,numpy as np,os
from identity import *
cv2.setNumThreads(4);D,FPS,O,JN=AR[:4];FPS=float(FPS);JN=[float(x) for x in JN.split(',')];N=len([x for x in os.listdir(D) if x.startswith('f_')]);I=[cv2.imread(f'{D}/f_{k+1:05d}_.png') for k in range(N)];h,w=I[0].shape[:2];g=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32) for x in I]
wall=np.array([x[int(.04*h):int(.12*h),int(.70*w):int(.97*w)].mean() for x in g]);allb=np.array([x.mean() for x in g]);hf=lambda z:np.abs(z[1:-1]-(z[:-2]+z[2:])/2);print('frames',N,'wall brightness each second',wall[::int(FPS)].round(1).tolist(),'largest one-frame step wall',round(float(hf(wall).max()),2),'at',round(float((hf(wall).argmax()+1)/FPS),2),'s; picture',round(float(hf(allb).max()),2))
# unexplained change: what stays after moving the previous picture along the measured motion
dis=cv2.DISOpticalFlow_create(1);r=[];yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
for a,b in zip(g,g[1:]):
    f=dis.calc(b.astype(np.uint8),a.astype(np.uint8),None);m=cv2.remap(a,xx+f[...,0],yy+f[...,1],cv2.INTER_LINEAR);r.append(float(np.abs(cv2.GaussianBlur(m-b,(0,0),1.5)).mean()))
r=np.array(r);med=np.array([np.median(r[max(0,i-9):i+10]) for i in range(len(r))]);z=r/med;print('unexplained change per frame: median',round(float(np.median(r)),3),'strongest jumps (sec, times the neighbourhood)',[(round(float((i+1)/FPS),2),round(float(z[i]),2)) for i in np.argsort(-z)[:6]])
for t in JN: k=int(t*FPS);s=slice(max(0,k-3),k+4);print('  join',t,'s: strongest change there',round(float(z[s].max()),2),'wall step',round(float(np.abs(np.diff(wall[max(0,k-3):k+5])).max()),2))
M=face(next(H.glob('*original_wavy*.png')));L=[]
for t in np.arange(0,N/FPS,.25):
    v=face(f'{D}/f_{min(N-1,int(t*FPS))+1:05d}_.png');L.append((round(float(t),2),None if v is None else round(float(np.linalg.norm(v[2]-M[2])),2)))
print('face to master (glasses on from about 2.3 s: only for steadiness)',L)
def grid(ts,name,box,size):
    c=[]
    for t in ts:
        k=min(N-1,int(t*FPS));x0,y0,x1,y1=box(k);q=cv2.resize(I[k][y0:y1,x0:x1],size,interpolation=cv2.INTER_AREA if (x1-x0)>size[0] else cv2.INTER_CUBIC);cv2.putText(q,f'{t:.2f}',(5,20),0,.6,(0,0,255),2);c.append(q)
    n=6;c+=[np.zeros_like(c[0])]*(-len(c)%n);cv2.imwrite(name,np.vstack([np.hstack(c[i:i+n]) for i in range(0,len(c),n)]),[1,90])
T=json.load(open(D+'/track.json')) if os.path.exists(D+'/track.json') else None
fb=lambda k:(lambda c:(max(0,int(c[0]-.21*w)),max(0,int(c[1]-.125*h)),min(w,int(c[0]+.21*w)),min(h,int(c[1]+.125*h))))(np.array(T['front'][k]).mean(0) if T else (w/2,h*.27))
grid(np.arange(5.6,min(N/FPS,10)-.01,.25),O+'_turn.jpg',fb,(300,315));grid(np.arange(0,N/FPS-.01,.34),O+'_all.jpg',lambda k:(0,0,w,h),(200,353));grid(np.arange(3.7,6.1,.1),O+'_hands.jpg',lambda k:(0,int(.12*h),w,h),(330,513));print('CHECK10_OK')
