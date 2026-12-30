"""photo_b.py FINISHED_FRAMES RAW_FRAMES HEAD_FRAME BODY_FRAME OUT.png : second start photo for everything after the sunglasses are on. Head with glasses from one moment, relaxed arms from another moment of the same clip."""
import cv2,sys,numpy as np
A,R,h,b,O=sys.argv[1:];a=cv2.imread(f'{A}/f_{int(h)+1:05d}_.png');c=cv2.imread(f'{R}/f_{int(b)+1:05d}_.png');H,W=a.shape[:2];Z=W/480;g=lambda x:cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(0,0),1.5*Z).astype(np.float32)
m=np.zeros((H,W),np.uint8);m[int(.385*H):int(.455*H),int(.34*W):int(.66*W)]=255;r=cv2.findTransformECC(g(a),g(c),np.array([[1,0,0],[0,1,0]],np.float32),cv2.MOTION_EUCLIDEAN,(3,100,1e-6),m,5);print('collar fit',round(r[0],3),r[1].round(3).tolist())
c=cv2.warpAffine(c,r[1],(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE);y=np.arange(H,dtype=np.float32)[:,None];x=np.arange(W,dtype=np.float32)[None]
# head and neck from A: border runs just above the shoulders and through the collar
top=np.interp(x[0],[0,.30*W,.37*W,.63*W,.70*W,W],[.30*H,.335*H,.415*H,.415*H,.335*H,.30*H])[None];w=1/(1+np.exp((y-top)/(5*Z)))
d=(cv2.GaussianBlur(a,(0,0),25*Z).astype(np.float32)-cv2.GaussianBlur(c,(0,0),25*Z).astype(np.float32));c2=np.clip(c+np.clip(d,-5,5)*np.clip(1-(y-top)/(.12*H),0,1)[...,None],0,255);o=a*w[...,None]+c2*(1-w[...,None]);cv2.imwrite(O,o.round().astype(np.uint8));print('PHOTO_B_OK')
