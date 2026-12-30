"""recolor.py : small colour corrections for continuity. Turn photo 2: the slim cream band becomes black. Jacket photo: the light line in the sole becomes black, as on the other boots."""
import cv2,numpy as np
P='/workspace/wa2/grwm/'
def band(src,dst,pt):
    a=cv2.imread(P+src).astype(np.float32);h,w=a.shape[:2];m=np.zeros((h,w),np.uint8);cv2.polylines(m,[np.array(pt,np.int32)],False,255,21,cv2.LINE_AA);l=a.mean(2);warm=a[...,2]-a[...,0];k=((m>0)&(l>95)&(warm>4)).astype(np.uint8);k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((5,5)));n,lb,st,_=cv2.connectedComponentsWithStats(k);k=np.isin(lb,[i for i in range(1,n) if st[i][4]>60]).astype(np.float32);k=cv2.GaussianBlur(cv2.dilate(k,np.ones((3,3))),(0,0),1.)[...,None]
    d=np.stack([24+(l-170)*.16]*3,2)+np.array([3,0,-1]);b=(a*(1-k)+d*k).clip(0,255).astype(np.uint8);cv2.imwrite(P+dst,b);return b
b=band('refs_p/s16_990631.png','refs_p/s16_black.png',[(460,219),(455,199),(445,177),(430,158),(411,146),(389,141),(369,145),(355,152)])
b2=band('refs_p/s15_990822.png','refs_p/s15_black.png',[(368,264),(361,245),(368,220),(383,204),(408,194),(429,195),(445,204),(455,218)])
c=cv2.imread(P+'refs_f/s11_990792.png');g=c.max(2);y0=1300;t=((g<62)).astype(np.uint8);t[:y0]=0;n,lb,st,_=cv2.connectedComponentsWithStats(t);t=np.isin(lb,[i for i in range(1,n) if st[i][4]>900 and st[i][2]<170]).astype(np.uint8);f=cv2.morphologyEx(t,cv2.MORPH_CLOSE,cv2.getStructuringElement(0,(9,31)));q=cv2.GaussianBlur(((f>0)&(t==0)).astype(np.float32),(0,0),1.2)[...,None];l=c.astype(np.float32).mean(2,keepdims=True);e=(c*(1-q)+(20+l*.09)*q).clip(0,255).astype(np.uint8);cv2.imwrite(P+'refs_f/s11_black.png',e)
z=lambda i,y0,y1,x0,x1:cv2.resize(i[y0:y1,x0:x1],(600,600),interpolation=2);cv2.imwrite(P+'review/z.jpg',np.hstack([z(b2,90,390,280,580),z(b2,350,1000,200,850)]));print('RECOLOR_OK')
