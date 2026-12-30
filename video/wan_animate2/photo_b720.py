"""photo_b720.py ARMS_PHOTO TORSO_PHOTO HEAD_FRAME|- OUT.png : full-size second start photo. Relaxed arms from the approved low-resolution photo B, torso from a finished 720x1280 frame, head with glasses from a finished 720x1280 frame of this clip."""
import cv2,sys,numpy as np
B,T,Hd,O=sys.argv[1:];t=cv2.imread(T);H,W=t.shape[:2];Z=W/480;b=cv2.resize(cv2.imread(B),(W,H),interpolation=cv2.INTER_LANCZOS4);b=cv2.addWeighted(b,1.5,cv2.GaussianBlur(b,(0,0),1.6),-.5,0)
g=lambda x:cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(0,0),1.5*Z).astype(np.float32);y=np.arange(H,dtype=np.float32)[:,None]/H;x=np.arange(W,dtype=np.float32)[None]/W
def fit(src,dst,box,mode=cv2.MOTION_AFFINE):
    m=np.zeros((H,W),np.uint8);x0,y0,x1,y1=box;m[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=255;r=cv2.findTransformECC(g(dst),g(src),np.array([[1,0,0],[0,1,0]],np.float32),mode,(3,150,1e-6),m,5);print('fit',round(r[0],3),r[1].round(3).tolist());return cv2.warpAffine(src,r[1],(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
def tone(a,ref,s=25,lim=8): d=cv2.GaussianBlur(ref,(0,0),s*Z).astype(np.float32)-cv2.GaussianBlur(a,(0,0),s*Z).astype(np.float32);return np.clip(a.astype(np.float32)+np.clip(d,-lim,lim),0,255)
sg=lambda v,s:1/(1+np.exp(-v/s));t2=tone(fit(t,b,(.27,.44,.73,.74)),b)
lo=np.interp(y[:,0],[0,.44,.62,.66,.74,1],[.20,.20,.22,.29,.31,.27])[:,None];hi=np.interp(y[:,0],[0,.44,.62,.66,.74,1],[.80,.80,.79,.72,.70,.74])[:,None]
w=sg(x-lo,.008)*sg(hi-x,.008)*sg(y-.575,.012);o=b*(1-w[...,None])+t2*w[...,None]
if Hd!='-':
    h=cv2.imread(Hd);h=fit(h,o.round().astype(np.uint8),(.36,.385,.64,.45),cv2.MOTION_EUCLIDEAN);top=np.interp(x[0],[0,.30,.37,.63,.70,1],[.30,.335,.415,.415,.335,.30])[None];w=sg(top-y,.006);o=o*(1-w[...,None])+h.astype(np.float32)*w[...,None]
cv2.imwrite(O,np.clip(o,0,255).round().astype(np.uint8));print('PHOTO_B720_OK')
