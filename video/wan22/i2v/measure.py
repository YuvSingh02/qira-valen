"""The three image-to-video clips beside the two Pilot 02 (step 1,500) clips. dlib environment. measure.py CLIP...
Face: same aligned crop and dlib distance to the approved V2 master as every earlier test (lower = closer), front-facing frames only.
Skin: strength of fine detail on cheeks, nose and forehead at one common face size; only fair between faces that are at least that large.
Motion: optical flow at half size. Body: ratios from pose.json."""
import json,os,sys
from pathlib import Path
import cv2,numpy as np
R=Path('/workspace/qira-valen');exec((R/'scripts/insta_v2/faces.py').read_text().split("\nref = ")[0])
W=Path('/workspace/wan_i2v');D=W/'review';D.mkdir(exist_ok=True);C=json.load(open(W/'clips.json'));F=cv2.FONT_HERSHEY_SIMPLEX
_,mf,me,_,_=face(next(Path('/workspace/hf/v2/hairstyle_references').glob('*original_wavy*.png')));dist=lambda e,r=me:None if e is None else round(float(np.linalg.norm(e-r)),3)
P=json.load(open(W/'pose.json')) if (W/'pose.json').exists() else {}
def skin(f):
    g=cv2.cvtColor(f,cv2.COLOR_BGR2LAB)[...,0].astype(np.float32);h=cv2.GaussianBlur(g,(0,0),1.2)-cv2.GaussianBlur(g,(0,0),4)
    return float(np.mean([h[y0:y1,x0:x1].std() for y0,y1,x0,x1 in ((205,245,95,130),(205,245,210,245),(195,225,155,185))]))
def save(Z,n):
    for q in range(94,40,-3):
        cv2.imwrite(str(D/n),Z,[1,q])
        if os.path.getsize(D/n)<545000: return
def put(Z,t,x,y,c=(0,0,0)): cv2.putText(Z,t,(x+4,y+22),F,.55,c,1,cv2.LINE_AA)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);res={}
print('master skin',round(skin(mf),2))
for c,v in C.items():
    if c not in sys.argv[1:]: continue
    fr=sorted(Path(v['frames']).glob('*.png'));s0=v['trim'];I=[cv2.imread(str(p)) for p in fr];h,w=I[0].shape[:2]
    T=[(k,)+face(fr[k])[1:] for k in range(0,len(fr),2)];src=face(v['source']) if v.get('source') else None
    ref=src[2] if src else next(t[2] for t in T if t[2] is not None);use=[t for t in T if t[0]>=s0];fi=[t for t in use if t[3]=='front'];d=[dist(t[2]) for t in fi];o=[dist(t[2],ref) for t in fi]
    g=[cv2.cvtColor(cv2.resize(i,(w//2,h//2),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for i in I];fl=[np.linalg.norm(dis.calc(a,b,None),axis=2) for a,b in zip(g[s0:],g[s0+1:])];p95=np.array([np.percentile(x,95) for x in fl])
    br=np.array([x.mean() for x in g]);sk=[(t[0],round(skin(t[1]),2)) for t in fi];n=len(sk)//4 or 1
    r=dict(size=[w,h],frames=len(fr),face_px=[round(min(t[4] for t in fi)),round(max(t[4] for t in fi))] if fi else None,checked=len(use),found=sum(t[2] is not None for t in use),front=len(fi),
     master_mean=round(float(np.mean(d)),3) if d else None,master_worst=max(d,default=None),master_best=min(d,default=None),start_to_master=dist(src[2]) if src else None,
     own_mean=round(float(np.mean(o)),3) if o else None,own_worst=max(o,default=None),own_last=o[-1] if o else None,
     skin_source=round(skin(src[1]),2) if src else None,skin_first_quarter=round(float(np.mean([x[1] for x in sk[:n]])),2) if sk else None,skin_last_quarter=round(float(np.mean([x[1] for x in sk[-n:]])),2) if sk else None,skin_mean=round(float(np.mean([x[1] for x in sk])),2) if sk else None,
     brightness=[round(float(br[k]),1) for k in (0,1,2,3,4,40,80)],brightness_jump_kept=round(float(np.abs(np.diff(br[s0:])).max()),2),flow_mean_px=round(float(np.mean([x.mean() for x in fl])*2),2),flow_p95_px=round(float(p95.mean()*2),2),jerk=round(float(np.abs(np.diff(p95)).mean()/p95.mean()),3),still_frames=int(sum(x.mean()<.05 for x in fl)))
    if c in P:
        B=[]
        for k,q in P[c]:
            if not q or k<s0: continue
            pt=lambda n:np.array(q[n][:2]);ok=lambda *n:all(q[x][2]>2 for x in n);sh=(pt('lsh')+pt('rsh'))/2;hp=(pt('lhip')+pt('rhip'))/2;tor=np.linalg.norm(sh-hp)
            leg=[np.linalg.norm(pt(a+'hip')-pt(a+'kn'))+np.linalg.norm(pt(a+'kn')-pt(a+'an')) for a in 'lr' if ok(a+'hip',a+'kn',a+'an')]
            B.append((k,round(float(np.linalg.norm(pt('lsh')-pt('rsh'))/tor),3) if ok('lsh','rsh','lhip','rhip') else None,round(float(max(leg)/tor),3) if leg else None,round(float(np.linalg.norm(pt('nose')-sh)/tor),3) if ok('nose','lsh','rsh','lhip','rhip') else None,round(q['box'][3]/h,3),q['people']))
        r['pose (frame, shoulder/torso, leg/torso, nose-shoulder/torso, box bottom, people)']=B
    r['face_track']=[(t[0],t[3],round(t[4]),dist(t[2]),dist(t[2],ref) if t[2] is not None else None) for t in T];res[c]=r
    ks=np.linspace(s0,len(fr)-1,9).round().astype(int);ch=int(280*h/w);G=np.full((ch+30,9*284,3),255,np.uint8)
    for i,k in enumerate(ks): G[30:30+ch,i*284:i*284+280]=cv2.resize(I[k],(280,ch),interpolation=cv2.INTER_AREA);put(G,f"{c} f{k}",i*284,0)
    save(G,f"{c}_frames.jpg")
    A=np.full((436,8*346,3),255,np.uint8);A[32:432,:340]=mf;put(A,'V2 MASTER',0,0,(0,0,190));j=1
    if src: A[32:432,346:686]=src[1];put(A,f'START PHOTO {dist(src[2])}',346,0,(0,0,190));j=2
    okf=[t for t in use if t[2] is not None]
    for i,k in enumerate(np.linspace(0,len(okf)-1,8-j).round().astype(int) if okf else []): t=okf[k];A[32:432,(i+j)*346:(i+j)*346+340]=t[1];put(A,f"{c} f{t[0]} {t[3]} {dist(t[2])}",(i+j)*346,0)
    save(A,f"{c}_faces.jpg")
[json.dump(r,open(D/f'{c}.json','w'),indent=1,default=float) for c,r in res.items()];print('MEASURE_OK')
for c,r in res.items(): print(c,json.dumps({k:v for k,v in r.items() if k!='face_track'},default=float));print('   ',r['face_track'])
