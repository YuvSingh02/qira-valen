"""finB.py cutsB.json OUT_PREFIX [preview] : Stage B finishing at 720x1280. Sky repair, RIFE per shot (never across a cut), light falling snow and the blown snow of shot 20 drawn at the true time of every picture. The 30 FPS video is every second picture of the 60 FPS video, so its pictures are the generated ones."""
import json,sys,cv2,numpy as np,subprocess,glob,os,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1);C=json.load(open(sys.argv[1]));OUT=sys.argv[2];PRE='preview' in sys.argv;W,H=720,1280;B='/workspace/wa2/base/output/';T=Path('/workspace/wa2/finB');T.mkdir(exist_ok=True);CLOSE={'b_h1','b_s02','b_s05','b_s08','b_s10','b_s13','b_s14','b_s17','b_s18','b_s20'}
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'edit.py')).read().split('\n');ln=[l for l in src if l.startswith('PL=') or l.startswith('rg=')];exec('\n'.join(ln).split("CLOSE={")[0].rstrip(';'))
fit=lambda x,c:cv2.resize(x[0:853,192:672] if c else x,(W,H),interpolation=cv2.INTER_AREA if not c else cv2.INTER_CUBIC);SK={c:(fit(PL,c).astype(np.float32),fit(DE,c)) for c in (0,1)}
def sky(i,c):
    o,d=SK[c];h=int(.30*H) if c else int(.17*H);f=i[:h].astype(np.float32);e=cv2.GaussianBlur(np.abs(f-o[:h]).mean(2),(0,0),2.5);i[:h]=(f+d[:h]*np.exp(-(e/13)**2)[...,None]).clip(0,255).astype(np.uint8);return i
base=lambda n:'_'.join(n.split('_')[:2])
# ---- pictures of every shot, repaired, then doubled shot by shot
P60=[]
for n,a,k in C:
    c=int(base(n) in CLOSE);F=sorted(glob.glob(B+n+'/*.png'));assert len(F)>=a+k,(n,len(F));D=T/f'{n}_{a}_{k}'
    if not D.exists():
        D.mkdir()
        def one(j): cv2.imwrite(str(D/f'f_{j+1:05d}_.png'),sky(cv2.imread(F[a+j]),c))
        with ThreadPoolExecutor(16) as ex: list(ex.map(one,range(k)))
    if PRE: P60+=[(n,j/30,str(D/f'f_{j+1:05d}_.png')) for j in range(k)]
    else:
        D6=T/f'{n}_{a}_{k}_60'
        if not D6.exists(): r=subprocess.run(['python3','-B','/workspace/qira-valen/video/wan_animate2/rife.py',str(D),str(D6),str(k),'8402'],capture_output=True,text=True);print(n,r.stdout.strip()[-60:],r.stderr[-300:],flush=True)
        G=sorted(glob.glob(str(D6/'*.png')));assert len(G) in(2*k-1,2*k),(n,len(G));P60+=[(n,j/60,G[min(j,len(G)-1)]) for j in range(2*k)]
fps=30 if PRE else 60
# ---- falling snow: one continuous flurry, small and light, three depths
rng=np.random.default_rng(7);N=170;dep=rng.uniform(0,1,N)**1.6;X0=rng.uniform(-60,W+60,N);Y0=rng.uniform(0,H+80,N);vy=70+190*dep;am=rng.uniform(8,30,N);fr=rng.uniform(.25,.7,N);ph=rng.uniform(0,6.28,N);rad=1.5+2.9*dep;op=.45+.42*rng.uniform(0,1,N)
def dots(im,xs,ys,rs,os_,dy=0,dx=0):
    L=np.zeros((H,W),np.float32)
    for x,y,r,o,vy_,vx_ in zip(xs,ys,rs,os_,np.broadcast_to(dy,np.shape(xs)),np.broadcast_to(dx,np.shape(xs))):
        m=int(r*2.6+abs(vy_)/2+abs(vx_)/2+3);x0,y0=int(x)-m,int(y)-m;x1,y1=x0+2*m+1,y0+2*m+1
        if x1<=0 or y1<=0 or x0>=W or y0>=H: continue
        a0,a1,b0,b1=max(0,x0),min(W,x1),max(0,y0),min(H,y1);yy,xx=np.mgrid[b0:b1,a0:a1].astype(np.float32);ln_=np.hypot(vx_,vy_)+1e-6;ux,uy=vx_/ln_,vy_/ln_;t=np.clip((xx-x)*ux+(yy-y)*uy,-ln_/2,ln_/2);d2=(xx-x-t*ux)**2+(yy-y-t*uy)**2;g=o*np.exp(-d2/(2*(r*.62)**2))*min(1,2.2*r/(2.2*r+ln_));L[b0:b1,a0:a1]=1-(1-L[b0:b1,a0:a1])*(1-g)
    return im*(1-L[...,None])+np.array([252,248,244],np.float32)*L[...,None]
BL=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'blow.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'blow.json')) else None
if BL:
    r2=np.random.default_rng(11);M=2600;te=BL['t0']+r2.beta(1.3,2.2,M)*BL['dur'];sx=r2.normal(0,BL['sx'],M);sy=r2.normal(0,BL['sy'],M);an=r2.uniform(0,6.283,M);sp=r2.gamma(2.,.5,M);dvx=np.cos(an)*sp*290;dvy=np.sin(an)*sp*200-70;vz=r2.uniform(.3,2.0,M);rr=.8+1.9*r2.beta(1.2,3.,M);oo=r2.uniform(.35,.9,M);li=r2.uniform(.6,1.25,M)
def puff(im,t):
    a=t-te;k=(a>0)&(a<li);s=1/np.clip(1-vz*a*.62,.18,9);drag=(1-np.exp(-2.2*np.clip(a,0,9)))/2.2;x=BL['x']+(sx+dvx*drag*1.6)*s;y=BL['y']+(sy+dvy*drag*1.5+130*a*a)*s+18*a;o=oo*np.clip((li-a)/.3,0,1)*np.clip(a/.03,0,1)
    if not k.any(): return im
    b=np.zeros((H//8,W//8),np.float32);np.add.at(b,(np.clip(y[k]/8,0,H//8-1).astype(int),np.clip(x[k]/8,0,W//8-1).astype(int)),o[k]);b=cv2.resize(cv2.GaussianBlur(b,(0,0),5.5),(W,H),interpolation=cv2.INTER_CUBIC);b=1-np.exp(-b*1.1);im=im*(1-.45*b[...,None])+np.array([250,246,243],np.float32)*.45*b[...,None]
    return dots(im,x[k],y[k],(rr*s)[k].clip(.6,11),(o/np.sqrt(np.clip(s,1,9)))[k],(dvy*np.exp(-2.2*a)*s/45)[k],(dvx*np.exp(-2.2*a)*s/45)[k])
BR=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'breath.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'breath.json')) else {}
nz=np.random.default_rng(5);NZ=[cv2.GaussianBlur(nz.normal(0,1,(H//4,W//4)).astype(np.float32),(0,0),s_) for s_ in (5,11,22)];NZ=sum(a/a.std()*w_ for a,w_ in zip(NZ,(.5,.8,1.)))
def breath(im,t,e):  # cold breath: a soft cloud that leaves the mouth, grows, drifts and fades
    a=t-e['t0']
    if a<=0 or a>1.1: return im
    g=1-np.exp(-3.2*a);cx,cy=e['x']+e['dx']*g,e['y']+e['dy']*g-14*a;rx,ry=16+92*g,11+58*g;yy,xx=np.mgrid[0:H//4,0:W//4].astype(np.float32)*4;d=((xx-cx)/rx)**2+((yy-cy)/ry)**2;n_=np.roll(NZ,(int(-30*a),int(14*a)),(0,1));m=np.clip(np.exp(-d*1.25)*(1+.55*n_),0,1.4)*np.clip(a/.07,0,1)*np.clip((1.1-a)/.75,0,1)*e.get('o',.5);m=cv2.resize(cv2.GaussianBlur(m,(0,0),1.2),(W,H),interpolation=cv2.INTER_CUBIC)[...,None].clip(0,.75);return im*(1-m)+np.array([246,243,241],np.float32)*m
def make(q):
    i,(n,t,f)=q;g=i/fps;im=cv2.imread(f).astype(np.float32)
    if BL and base(n)=='b_s20': im=puff(im,t)
    for e_ in BR.get(base(n),[]): im=breath(im,t,e_)
    y=(Y0+vy*g)%(H+80)-40;x=(X0+16*g*(.4+dep)+am*np.sin(6.283*fr*g+ph)+60)%(W+120)-60;return dots(im,x,y,rad,op,vy/75).clip(0,255).astype(np.uint8)
enc=lambda r,o:subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(r),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',o],stdin=subprocess.PIPE)
E=[(1,enc(30,OUT+'_30fps.mp4'))] if PRE else [(2,enc(30,OUT+'_30fps.mp4')),(1,enc(60,OUT+'_60fps.mp4'))];S=[]
with ThreadPoolExecutor(40) as ex:
    Q=list(enumerate(P60))
    for b in range(0,len(Q),160):
        for (i,_),im in zip(Q[b:b+160],ex.map(make,Q[b:b+160])):
            for m,p in E:
                if i%m==0: p.stdin.write(im.tobytes())
            if i%(fps//3)==0: s_=cv2.resize(im,(150,267),interpolation=cv2.INTER_AREA);cv2.putText(s_,f'{i/fps:.1f} {_[0][2:]}',(3,14),0,.42,(0,0,255),1);S.append(s_)
for _,p in E: p.stdin.close();p.wait()
S+=[S[0]*0]*(-len(S)%15);cv2.imwrite(OUT+'_sheet.jpg',np.vstack([np.hstack(S[i:i+15]) for i in range(0,len(S),15)]),[1,90]);print('FINB_OK',len(P60),'pictures',round(len(P60)/fps,2),'s')
