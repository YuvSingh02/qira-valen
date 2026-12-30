"""final_check.py FRAMES RAW_FRAMES N FPS DRIVER.mp4 START_PHOTO PREV_FRAMES PREV_N OUT_PREFIX : face drift, flicker, repeated frames, speed against Blender, finger and face sheets."""
import sys,json;AR=sys.argv[1:];sys.argv=['x']
import cv2,numpy as np
from identity import *
cv2.setNumThreads(4);D,RAW,N,FPS,DRV,SP,PD,PN,O=AR;N=int(N);PN=int(PN);FPS=float(FPS);rd=lambda d,k:cv2.imread(f'{d}/f_{k+1:05d}_.png');I=[rd(D,k) for k in range(N)];Q=[rd(PD,k) for k in range(PN)];H0,W0=I[0].shape[:2]
M=face(next(H.glob('*original_wavy*.png')));SF=face(SP);mast=[M]+[face(next(H.glob(f'*{n}*.png'))) for n in ('messy_bun','straight','ponytail','wet')];mean={k:np.mean([prop(t[1])[k] for t in mast]) for k in prop(M[1])}
import tempfile,os
def meas(d,k):
    v=face(f'{d}/f_{k+1:05d}_.png')
    return None if v is None else (v,round(float(np.linalg.norm(v[2]-M[2])),3),round(float(np.linalg.norm(v[2]-SF[2])),3))
R={};cells=[]
for nm,d,n,fps in (('final',D,N,FPS),('preview3',PD,PN,24.)):
    for t in np.arange(0,1.9,.15): 
        r=meas(d,int(round(t*fps)));R.setdefault(nm,[]).append((round(float(t),2),None if r is None else r[1],None if r is None else r[2]))
bare=lambda nm:[x[1] for x in R[nm] if x[1]];print('face to master, before the glasses: final',R['final'],'mean',round(np.mean(bare('final')),3));print('   preview3 mean',round(np.mean(bare('preview3')),3),[x[1] for x in R['preview3']])
op=[x for x in R['final'] if 1.35<=x[0]<=1.85];print('eyes open: final',[x[1] for x in op],'preview3',[x[1] for x in R['preview3'] if 1.35<=x[0]<=1.85])
worn=[(round(k/FPS,2),(meas(D,k) or (0,None))[1]) for k in range(int(3.6*FPS),N,int(.3*FPS))];print('with glasses (eyes covered, only for steadiness)',worn)
def cell(v,t):
    c,_=crop(v[0],v[1]);z=np.full((604,430,3),255,np.uint8);z[44:]=c;cv2.putText(z,t,(8,30),0,.72,(30,30,30),2,16);return z
rows=[]
for nm,d,fps in (('Preview 3',PD,24.),('Final',D,FPS)):
    L=[cell(M,'Approved V2 master')]
    if nm=='Final': L.append(cell(SF,'Final: start photo'))
    else: L.append(cell(face('/workspace/wa2/start/start_photo3.png'),'Preview 3: start photo'))
    for t in (.3,1.45,1.6,1.8):
        r=meas(d,int(round(t*fps)));L.append(cell(r[0],f'{nm}: {t:.2f} s') if r else np.full((604,430,3),255,np.uint8))
    rows.append(np.hstack(L))
cv2.imwrite(O+'_faces.jpg',np.vstack(rows),[1,90])
def flick(F,sc):  # still wall and whole picture; fast changes only (difference to the mean of both neighbours)
    h,w=F[0].shape[:2];g=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32) for f in F];p=[x[int(.04*h):int(.16*h),int(.62*w):int(.95*w)] for x in g];m=np.array([x.mean() for x in p]);W1=np.array([x.mean() for x in g]);hf=lambda z:z[1:-1]-(z[:-2]+z[2:])/2;px=np.mean([np.abs(cv2.GaussianBlur(p[i]-(p[i-1]+p[i+1])/2,(0,0),1.5)).mean() for i in range(1,len(p)-1)]);return dict(wall_brightness_flicker=round(float(np.abs(hf(m)).max()),3),picture_brightness_flicker=round(float(np.abs(hf(W1)).max()),3),wall_shimmer=round(float(px),3),brightness_start_end=[round(float(W1[0]),1),round(float(W1[-1]),1)]),g
a,g=flick(I,1);b,_=flick(Q,1);print('flicker final',a);print('flicker preview3',b)
st=[float(np.abs(x-y).mean()) for x,y in zip(g,g[1:])];print('smallest change between neighbours',round(min(st),3),'largest',round(max(st),2),'repeated frames',sum(x<.02 for x in st))
sharp=[float(cv2.Laplacian(x[int(.12*H0):int(.45*H0),int(.25*W0):int(.75*W0)],cv2.CV_32F).var()) for x in g];r=np.array(sharp);al=r[1:-1]/((r[:-2]+r[2:])/2);print('sharpness swing between neighbours (every other frame soft = interpolation)',round(float(np.abs(al-1).max()),3),'mean',round(float(np.abs(al-1).mean()),4),'even/odd',round(float(r[::2].mean()/r[1::2].mean()),4))
c=cv2.VideoCapture(DRV);B=[]
while (x:=c.read())[0]: B.append(cv2.resize(cv2.cvtColor(x[1],cv2.COLOR_BGR2GRAY),(W0//2,H0//2)))
dis=cv2.DISOpticalFlow_create(1);s=[cv2.resize(x,(W0//2,H0//2)).astype(np.uint8) for x in g];fl=lambda G:np.array([np.percentile(np.linalg.norm(dis.calc(p,q,None),axis=2),95) for p,q in zip(G,G[1:])]);sm=lambda x:np.convolve(x,np.ones(5)/5,'same');q,b=sm(fl(s)),sm(fl(B));co={L:float(np.corrcoef(q[12:-12],np.roll(b,L)[12:-12])[0,1]) for L in range(-8,9)};L=max(co,key=co.get);print('speed against Blender: frames',len(B),len(I),'match',round(co[0],3),'best',round(co[L],3),'at lag',L,'frames')
T=json.load(open(D+'/track.json'));Hn=np.array(T['hinge']);z=W0/480;cs=int(95*z);S=[]
for k in range(0,int(N*.92),max(1,N//30)):
    row=[]
    for side in (0,1):
        x,y=Hn[k][side];x+=(-30 if side==0 else 30)*z;y+=18*z;x0=int(np.clip(x-cs/2,0,W0-cs));y0=int(np.clip(y-cs/2,0,H0-cs));q=cv2.resize(I[k][y0:y0+cs,x0:x0+cs],(230,230),interpolation=cv2.INTER_AREA);row.append(q)
    row=np.hstack(row);cv2.putText(row,f'{k}',(4,18),0,.6,(0,0,255),2);S.append(row)
for n in (0,1): P=S[n*15:(n+1)*15];P+=[np.zeros_like(S[0])]*(-len(P)%4);cv2.imwrite(f'{O}_hands{n+1}.jpg',np.vstack([np.hstack(P[i:i+4]) for i in range(0,len(P),4)]),[1,90])
E_=[cv2.resize(I[k],(360,640),interpolation=cv2.INTER_AREA) for k in range(N-20,N,4)];cv2.imwrite(O+'_end.jpg',np.hstack(E_),[1,90]);print('FINAL_CHECK_OK')
