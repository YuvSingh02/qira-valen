"""matteB.py : person cut out onto the one terrace. Shots with the master trousers keep the real lower part untouched. refsB -> refsB_p"""
import os,time,glob,cv2,numpy as np
os.environ['U2NET_HOME']='/workspace/mat/models';import onnxruntime as ort;ort.preload_dlls();from rembg import new_session,remove
S=new_session('birefnet-portrait',providers=['CUDAExecutionProvider','CPUExecutionProvider']);P='/workspace/wa2/grwm/';C={'h1','s02','s05','s08','s10','s13','s14','s17','s18','s20'};U={'s06','s11','s19'};t0=time.time();os.makedirs(P+'refsB_p',exist_ok=True)
while time.time()-t0<3600:
    n=0
    for f in sorted(glob.glob(P+'refsB/*.png')):
        b=os.path.basename(f);o=P+'refsB_p/'+b
        if os.path.exists(o) or time.time()-os.path.getmtime(f)<1.5: continue
        a=cv2.imread(f);k=b.split('_')[0];pl=cv2.imread(P+('plate_close.png' if k in C else 'plate_full.png')).astype(np.float32);m=remove(cv2.cvtColor(a,cv2.COLOR_BGR2RGB),session=S,only_mask=True).astype(np.float32)/255;y=np.arange(1536)[:,None]
        if k in U: m=np.maximum(m,np.clip((y-820)/60,0,1)*np.ones_like(m))
        elif k not in C: g=cv2.GaussianBlur(cv2.erode(cv2.imread(P+f'refB_{k}_m.png',0),np.ones((9,9))),(0,0),12).astype(np.float32)/255;m=np.maximum(m,g*np.clip((y-1235)/50,0,1))
        r=(a*m[...,None]+pl*(1-m[...,None])).clip(0,255).astype(np.uint8);cv2.imwrite(o[:-4]+'.tmp.png',r);os.rename(o[:-4]+'.tmp.png',o);print('MAT',b,flush=True);n+=1
    if os.path.exists(P+'matteB_stop') and not n: break
    time.sleep(1)
