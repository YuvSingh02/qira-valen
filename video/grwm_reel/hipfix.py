"""hipfix.py ID.. : smooths the outline of the trousers at the hips (a step of a few pixels where master trousers and painted part meet). Each row is only moved sideways."""
import cv2,numpy as np,sys
P='/workspace/wa2/grwm/';R=[]
for q in sys.argv[1:]:
    f=P+q+'.png';a=cv2.imread(f);h,w=a.shape[:2];l=a.astype(int);d=(l.mean(2)<92)&(l[...,2]-l[...,0]>2)&(l[...,2]-l[...,0]<48)&(l[...,2]-l[...,1]<34);d=d.astype(np.uint8);d[:1060]=0;d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((7,7)));d=cv2.morphologyEx(d,cv2.MORPH_CLOSE,np.ones((21,21)));n,lb,st,_=cv2.connectedComponentsWithStats(d);i=1+int(np.argmax(st[1:,4]));T=lb==i;ys=np.arange(max(st[i][1]+12,1075),1500);Le=[];Ri=[];Y=[]
    for y in ys:
        x=np.where(T[y,150:714])[0]
        if len(x)>200: Y.append(y);Le.append(x[0]+150);Ri.append(x[-1]+150)
    Y=np.array(Y);E=[np.array(Le,float),np.array(Ri,float)];S=[]
    for e in E:
        w_=np.ones(len(Y))
        for _ in range(12): c=np.polyfit(Y,e,3,w=w_);r=e-np.polyval(c,Y);w_=1/(1+(r/3.)**2)
        S.append(np.polyval(c,Y))
    dl,dr=np.zeros(h),np.zeros(h);k=slice(Y[0],Y[-1]+1);fy=np.arange(Y[0],Y[-1]+1);dl[k]=np.interp(fy,Y,cv2.GaussianBlur((E[0]-S[0]).astype(np.float32)[:,None],(1,5),0)[:,0]);dr[k]=np.interp(fy,Y,cv2.GaussianBlur((E[1]-S[1]).astype(np.float32)[:,None],(1,5),0)[:,0]);sl=np.zeros(h);sr=np.zeros(h);sl[k]=np.interp(fy,Y,S[0]);sr[k]=np.interp(fy,Y,S[1]);fd=np.zeros(h);fd[k]=np.clip((fy-Y[0])/14,0,1)*np.clip((1420-fy)/60,0,1);dl=np.clip(dl,-26,26)*fd;dr=np.clip(dr,-26,26)*fd
    X=np.tile(np.arange(w,dtype=np.float32),(h,1));Yy=np.tile(np.arange(h,dtype=np.float32)[:,None],(1,w));B=lambda c:np.clip(1-np.abs(X-c[:,None])/75,0,1);M=X+(dl[:,None]*B(sl)+dr[:,None]*B(sr)).astype(np.float32);o=cv2.remap(a,M.astype(np.float32),Yy,cv2.INTER_CUBIC);cv2.imwrite(P+q+'_h.png',o);print(q,'step left',np.abs(dl).max().round(1),'right',np.abs(dr).max().round(1),'rows',Y[0],Y[-1]);c=slice(1040,1480);R.append(np.vstack([a[c,110:750],o[c,110:750]]))
cv2.imwrite(P+'review/z.jpg',np.hstack(R));print('HIP_OK')
