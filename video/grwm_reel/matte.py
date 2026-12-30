"""matte.py : watches refs/, cuts the person out (BiRefNet portrait, processor) and puts her on the one terrace plate; contact shadow on the deck kept -> refs/ID_SEED_p.png"""
import os,sys,time,glob,cv2,numpy as np
os.environ['U2NET_HOME']='/workspace/mat/models';import onnxruntime as ort;ort.preload_dlls();from rembg import new_session,remove
S=new_session(sys.argv[1] if len(sys.argv)>1 else 'birefnet-portrait',providers=['CUDAExecutionProvider','CPUExecutionProvider']);P='/workspace/wa2/grwm/';C={'s02','s05','s08','s10','s13','s14','s17','s18','s20'};t0=time.time();os.makedirs(P+'refs_p',exist_ok=True)
while time.time()-t0<3000:
    n=0
    for f in sorted(glob.glob(P+'refs/*.png')):
        b=os.path.basename(f);o=P+'refs_p/'+b
        if os.path.exists(o) or time.time()-os.path.getmtime(f)<1.5: continue
        a=cv2.imread(f);k=b[:3];t=time.time();pl=cv2.imread(P+('plate_close.png' if k in C else 'plate_full.png')).astype(np.float32);m=remove(cv2.cvtColor(a,cv2.COLOR_BGR2RGB),session=S,only_mask=True).astype(np.float32)/255
        if k not in C:
            g=cv2.GaussianBlur(cv2.erode(cv2.imread(P+f'ref_{k}_m.png',0),np.ones((9,9))),(0,0),12).astype(np.float32)/255;y=np.clip((np.arange(1536)-1255)/50,0,1)[:,None];m=np.maximum(m,g*y)
        r=(a*m[...,None]+pl*(1-m[...,None])).clip(0,255).astype(np.uint8);cv2.imwrite(o[:-4]+'.tmp.png',r);os.rename(o[:-4]+'.tmp.png',o);print('MAT',b,round(time.time()-t,1),flush=True);n+=1
    if os.path.exists(P+'matte_stop') and not n: break
    time.sleep(1)
