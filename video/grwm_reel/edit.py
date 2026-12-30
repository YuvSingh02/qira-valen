"""edit.py cuts.json OUT.mp4 [WxH] : hard cuts, one camera, 30 pictures per second. Sheet of every shot beside it."""
import json,sys,cv2,numpy as np,subprocess,glob,os
C=json.load(open(sys.argv[1]));W,Hh=map(int,(sys.argv[3] if len(sys.argv)>3 else '576x1024').split('x'));B='/workspace/wa2/base/output/'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{Hh}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE);t=0;R=[];miss=[]
for n,a,k in C:
    F=sorted(glob.glob(B+n+'/*.png'))
    if len(F)<a+k: miss.append((n,len(F)));continue
    for f in F[a:a+k]:
        i=cv2.imread(f);i=i if i.shape[1]==W else cv2.resize(i,(W,Hh),interpolation=cv2.INTER_LANCZOS4);p.stdin.write(i.tobytes())
    r=[cv2.resize(cv2.imread(F[a+j]),(180,320),interpolation=cv2.INTER_AREA) for j in np.linspace(0,k-1,6).astype(int)];r=np.hstack(r);cv2.putText(r,f'{n[2:]} {t/30:.1f}s',(4,18),0,.55,(0,0,255),2);R.append(r);t+=k
p.stdin.close();p.wait();R+=[R[0]*0]*(len(R)%2);cv2.imwrite(sys.argv[2][:-4]+'.jpg',np.vstack([np.hstack(R[j:j+2]) for j in range(0,len(R),2)]),[1,90]);print('EDIT_OK',t,'pictures',round(t/30,2),'s missing',miss)
