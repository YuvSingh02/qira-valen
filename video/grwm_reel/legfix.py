"""legfix.py : opening photo 713. The mask had cut a notch into one calf; that lower leg is replaced by the mirrored other one."""
import cv2,numpy as np
P='/workspace/wa2/grwm/';a=cv2.imread(P+'refs_f/s01_990713.png').astype(np.float32);pl=cv2.imread(P+'plate_full.png').astype(np.float32);o=a.copy();h,w=a.shape[:2]
L=[(450,935),(453,960),(459,1000),(462,1050),(461,1080),(469,1120),(477,1160),(473,1200),(471,1225),(474,1260),(479,1300),(480,1310)];R=[(541,1312),(541,1307),(546,1280),(552,1240),(554,1200),(551,1160),(545,1120),(544,1080),(547,1050),(555,1000),(568,960),(576,935)]
f=lambda p:(881-p[0],p[1]);m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.array([f(p) for p in L+R],np.int32)],255);m=cv2.GaussianBlur(m,(0,0),1.3).astype(np.float32)[...,None]/255
g=np.zeros((h,w),np.float32);g[975:1306,318:424]=1;g=cv2.GaussianBlur(g,(0,0),1.5)[...,None];M=np.float32([[-1,0,881],[0,1,0]]);q=cv2.warpAffine(a,M,(w,h))
y=np.clip((np.arange(h)-948)/26,0,1)[:,None,None]*np.clip((1311-np.arange(h))/5,0,1)[:,None,None];s=slice(1130,1290);t=(a[s,345:375].mean((0,1))/q[s,345:375].mean((0,1)));q=q*(1+(t-1)*.6)
o=o*(1-g*y)+pl*g*y;o=o*(1-m*y)+q*m*y;o=o.clip(0,255).astype(np.uint8);cv2.imwrite(P+'refs_f/s01_legs.png',o);cv2.imwrite(P+'review/z.jpg',cv2.resize(o[880:1536,180:680],(680,892),interpolation=3));print('LEG_OK',t)
