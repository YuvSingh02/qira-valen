"""cutfix.py SRC(refs/..png) FACE(refs_f or refs_p/..png) OUT SCALE FEET_Y : person cut out, evenly scaled, put on the clean plate with a soft contact shadow"""
import os,sys,cv2,numpy as np
os.environ['U2NET_HOME']='/workspace/mat/models';from rembg import new_session,remove
P='/workspace/wa2/grwm/';S=new_session('birefnet-portrait',providers=['CPUExecutionProvider']);a=cv2.imread(P+sys.argv[1]);f=cv2.imread(P+sys.argv[2]);pl=cv2.imread(P+'plate_full.png').astype(np.float32);m=remove(cv2.cvtColor(a,cv2.COLOR_BGR2RGB),session=S,only_mask=True).astype(np.float32)/255
k,fy=float(sys.argv[4]),float(sys.argv[5]);ys,xs=np.where(m>.5);y1=ys.max();cx=xs.mean();M=np.float32([[k,0,432-k*cx],[0,k,fy-k*y1]]);h,w=m.shape;F=cv2.warpAffine(f,M,(w,h),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);Q=cv2.warpAffine(m,M,(w,h),flags=cv2.INTER_LINEAR);print('feet',y1,'top',ys.min(),'->',fy)
b=(Q>.5).astype(np.float32);low=b.copy();low[:int(fy-75)]=0;s1=cv2.GaussianBlur(cv2.warpAffine(low,np.float32([[1,0,10],[0,1,8]]),(w,h)),(0,0),16);s2=cv2.GaussianBlur(cv2.warpAffine(low,np.float32([[1,0,2],[0,1,6]]),(w,h)),(0,0),5);bg=pl*(1-.42*np.clip(s1*1.5,0,1)[...,None])*(1-.35*np.clip(s2,0,1)[...,None])
Q=cv2.erode(Q,np.ones((2,2)))[...,None];cv2.imwrite(P+sys.argv[3],(F*Q+bg*(1-Q)).clip(0,255).astype(np.uint8));print('CUT_OK')
