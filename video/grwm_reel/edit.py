"""edit.py cuts.json OUT.mp4 [WxH] : hard cuts, one camera, 30 pictures per second. Sheet of every shot beside it."""
import json,sys,cv2,numpy as np,subprocess,glob,os
C=json.load(open(sys.argv[1]));W,Hh=map(int,(sys.argv[3] if len(sys.argv)>3 else '576x1024').split('x'));B='/workspace/wa2/base/output/'
PL=cv2.imread('/workspace/wa2/grwm/plate_full.png');m=np.zeros(PL.shape[:2],np.uint8);cv2.fillPoly(m,[np.array([(303,116),(352,106),(374,102),(462,104),(484,134),(482,160),(468,180),(516,236),(380,228),(366,214),(300,146)])],255)
rg=(cv2.dilate(m,np.ones((61,61)))>0)&(cv2.dilate(m,np.ones((9,9)))==0);yy,xx=np.where(rg);lu=PL[rg].mean(1);ok=lu>np.percentile(lu,45);A_=np.c_[np.ones(ok.sum()),xx[ok],yy[ok]];Y_,X_=np.mgrid[:PL.shape[0],:PL.shape[1]];K_=np.stack([(lambda q:q[0]+q[1]*X_+q[2]*Y_)(np.linalg.lstsq(A_,PL[rg][ok][:,c].astype(float),rcond=None)[0]) for c in range(3)],2);w_=cv2.GaussianBlur(m,(0,0),3).astype(np.float32)[...,None]/255;CL=PL*(1-w_)+K_*w_;DE=(CL-PL).astype(np.float32);CLOSE={'r_s02','r_s05','r_s08','r_s10','r_s13','r_s14','r_s17','r_s18','r_s20'}
def fit(x,c): return cv2.resize(x[0:853,192:672] if c else x,(W,Hh),interpolation=cv2.INTER_AREA if not c else cv2.INTER_CUBIC)
SK={c:(fit(PL,c).astype(np.float32),fit(DE,c)) for c in (0,1)}
def sky(i,n):  # leftovers of the plate in the sky, only where the plate itself is visible
    o,d=SK[int(n[:5] in CLOSE)];h=int(.30*Hh) if n[:5] in CLOSE else int(.17*Hh);f=i[:h].astype(np.float32);e=cv2.GaussianBlur(np.abs(f-o[:h]).mean(2),(0,0),2);i[:h]=(f+d[:h]*np.exp(-(e/13)**2)[...,None]).clip(0,255).astype(np.uint8);return i
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{Hh}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE);t=0;R=[];miss=[]
for n,a,k in C:
    F=sorted(glob.glob(B+n+'/*.png'))
    if len(F)<a+k: miss.append((n,len(F)));continue
    for f in F[a:a+k]:
        i=cv2.imread(f);i=i if i.shape[1]==W else cv2.resize(i,(W,Hh),interpolation=cv2.INTER_LANCZOS4);i=sky(i,n);p.stdin.write(i.tobytes())
    r=[cv2.resize(cv2.imread(F[a+j]),(180,320),interpolation=cv2.INTER_AREA) for j in np.linspace(0,k-1,6).astype(int)];r=np.hstack(r);cv2.putText(r,f'{n[2:]} {t/30:.1f}s',(4,18),0,.55,(0,0,255),2);R.append(r);t+=k
p.stdin.close();p.wait();R+=[R[0]*0]*(len(R)%2);cv2.imwrite(sys.argv[2][:-4]+'.jpg',np.vstack([np.hstack(R[j:j+2]) for j in range(0,len(R),2)]),[1,90]);print('EDIT_OK',t,'pictures',round(t/30,2),'s missing',miss)
