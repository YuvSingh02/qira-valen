import cv2,numpy as np,sys
P=sys.argv[1];R=[];X=int(sys.argv[4]) if len(sys.argv)>4 else 130
for k,y0 in ([(int(v.split(":")[0]),int(v.split(":")[1])) for v in sys.argv[3].split(",")] if len(sys.argv)>3 else ((4,495),(44,325),(60,170),(85,170))):
    a=cv2.imread(P%(k+1));c=cv2.convertScaleAbs(cv2.resize(a[y0:y0+110,X:X+220],None,fx=5,fy=5,interpolation=2),alpha=1.6,beta=14)
    for x in range(0,220,10): cv2.line(c,(x*5,0),(x*5,550),(0,80,0) if x%50 else (0,200,255),1);cv2.putText(c,str(X+x),(x*5+2,12),0,.4,(0,0,255),1)
    for y in range(0,110,10): cv2.line(c,(0,y*5),(1100,y*5),(0,80,0),1);cv2.putText(c,str(y0+y),(2,y*5+12),0,.4,(0,0,255),1)
    cv2.putText(c,f'f{k}',(1000,60),0,1.4,(255,0,0),3);R.append(c)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[:2]),np.hstack(R[2:])]),[1,88])
