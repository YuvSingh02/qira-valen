"""tint.py ID.png .. : trousers that came out black in a close shot get the brown of the other photos (dark area below the jacket only)"""
import cv2,numpy as np,sys
for f in sys.argv[1:]:
    p='/workspace/wa2/grwm/refs_p/'+f;a=cv2.imread(p).astype(np.float32);h,w=a.shape[:2];l=a.mean(2);sat=a.max(2)-a.min(2);m=((l<62)&(sat<26)).astype(np.uint8);m[:int(.80*h)]=0;n,lab,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7))));m=np.isin(lab,[i for i in range(1,n) if st[i][4]>4000]).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),1.6)[...,None];b=np.stack([l*.75+16,l*.8+20,l*.95+34],2);cv2.imwrite(p,(a*(1-m)+b*m).clip(0,255).astype(np.uint8));print('TINT',f,round(float(m.mean()),3))
