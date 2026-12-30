"""check.py ID : face distance per frame, contact sheets, face row, hand/glasses close-ups beside Blender, side-by-side video. facev python."""
import sys,json,subprocess,cv2,numpy as np
from pathlib import Path
R=Path('/workspace/qira-valen');exec((R/'scripts/insta_v2/faces.py').read_text().split("\nref = ")[0]);W=Path('/workspace/wa2');I=sys.argv[1];SP=sys.argv[2] if len(sys.argv)>2 else 'start_photo.png';D=W/'review';D.mkdir(exist_ok=True)
_,mf,me,_,_=face(next(Path('/workspace/hf/v2/hairstyle_references').glob('*original_wavy*.png')));_,sf,se,_,_=face(W/'start'/SP)
P=sorted((W/'base/output'/I).glob('*.png'))[:120];F=[cv2.imread(str(p)) for p in P];h,w=F[0].shape[:2]
c=cv2.VideoCapture(str(W/'base/input/drive.mp4'));B=[]
while (r:=c.read())[0]: B.append(cv2.resize(r[1],(w,h)))
put=lambda Z,t,x,y,s=.5:cv2.putText(Z,t,(x+3,y),0,s,(0,0,200),1,cv2.LINE_AA)
T=[]
for k in range(0,len(P),4):
    _,f,e,how,px=face(P[k]);T.append((k,f,None if e is None else round(float(np.linalg.norm(e-me)),3),None if e is None else round(float(np.linalg.norm(e-se)),3),how))
g=lambda L:[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in L];dis=cv2.DISOpticalFlow_create(1);fl=lambda G:np.array([np.percentile(np.linalg.norm(dis.calc(a,b,None),axis=2),95) for a,b in zip(G,G[1:])]);gq,gb=g(F),g(B);q,b=fl(gq),fl(gb);sm=lambda x:np.convolve(x,np.ones(5)/5,'same')
lag=max(range(-8,9),key=lambda s:np.corrcoef(sm(q)[10:-10],np.roll(sm(b),s)[10:-10])[0,1])
bare=[t for t in T if t[0]<60 and t[2]];worn=[t for t in T if t[0]>=60 and t[2]]
res=dict(frames=len(F),blender_frames=len(B),size=[w,h],start_photo_to_master=round(float(np.linalg.norm(se-me)),3),before_glasses=round(np.mean([t[2] for t in bare]),3) if bare else None,with_glasses=round(np.mean([t[2] for t in worn]),3) if worn else None,to_start_before=round(np.mean([t[3] for t in bare]),3) if bare else None,motion_match=round(float(np.corrcoef(sm(q),sm(b))[0,1]),3),lag_frames=lag,brightness=[round(float(gq[k].mean()),1) for k in (0,1,2,4,30,60,90,119)],jumps=[int(k) for k in np.where(np.abs(np.diff([x.mean() for x in gq]))>1.5)[0]],faces=[(t[0],t[2],t[3],t[4]) for t in T])
json.dump(res,open(D/f'{I}.json','w'),indent=1,default=float);print(json.dumps(res,default=float))
ks=[0,16,24,32,40,48,56,64,72,80,88,96,104,112,119];cw=240;ch=int(cw*h/w);Z=np.zeros((2*ch,8*cw,3),np.uint8);sheet=[]
for part in (ks[:8],ks[7:]):
    Z=np.zeros((2*ch,8*cw,3),np.uint8)
    for i,k in enumerate(part):
        for j,L in enumerate((F,B)): Z[j*ch:(j+1)*ch,i*cw:(i+1)*cw]=cv2.resize(L[k],(cw,ch),interpolation=3)
        put(Z,f'f{k}',i*cw,16)
    sheet.append(Z)
cv2.imwrite(str(D/f'{I}_sheet1.jpg'),sheet[0],[1,90]);cv2.imwrite(str(D/f'{I}_sheet2.jpg'),sheet[1],[1,90])
for n,ks in (('hold',(0,8,16,24,30,36)),('raise',(42,46,50,54,58,62)),('slide',(66,70,74,78,82,86)),('adjust',(90,96,102,108,114,119))):
    y0,y1=(int(.42*h),int(.78*h)) if n=='hold' else (int(.14*h),int(.5*h)) if n!='raise' else (int(.2*h),int(.62*h));x0,x1=int(.06*w),int(.94*w);s=1.5;Z=[]
    for k in ks:
        a=cv2.resize(F[k][y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);put(a,f'f{k}',0,22,.7);Z.append(a)
    cv2.imwrite(str(D/f'{I}_{n}.jpg'),np.vstack([np.hstack(Z[:3]),np.hstack(Z[3:])]),[1,90])
A=[cv2.resize(mf,(300,353)),cv2.resize(sf,(300,353))]+[cv2.resize(t[1],(300,353)) for t in T[::7] if t[2]][:6];[put(a,x,0,20,.6) for a,x in zip(A,['V2 master','start photo']+[f'f{t[0]} {t[2]}' for t in T[::7] if t[2]])];cv2.imwrite(str(D/f'{I}_faces.jpg'),np.hstack(A),[1,90])
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(W/'final'/f'{I}.mp4'),'-i',str(W/'base/input/drive.mp4'),'-filter_complex','[0:v]scale=out_color_matrix=bt709[a];[1:v]scale=out_color_matrix=bt709[b];[a][b]hstack','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(D/f'{I}_beside_blender.mp4')]);print('CHECK_OK')
