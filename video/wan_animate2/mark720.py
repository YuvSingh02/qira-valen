"""mark720.py FRAMES K X0 Y0 W H OUT.jpg [KEYS.json] : large, brightened view of the glasses with a pixel grid, for marking by hand. With KEYS the marked outline is drawn."""
import cv2,sys,json,numpy as np
D,k,x0,y0,w,h,O=sys.argv[1:8];k,x0,y0,w,h=map(int,(k,x0,y0,w,h));i=cv2.imread(f'{D}/f_{k+1:05d}_.png')[y0:y0+h,x0:x0+w];s=1200/w;j=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);j=(255*(j/255.)**.55).astype(np.uint8)
if len(sys.argv)>8:
    q=[q for q in json.load(open(sys.argv[8]))['frames'] if q['frame']==k]
    for P in ([q[0]['front']]+q[0]['lenses'] if q else []): cv2.polylines(j,[((np.array(P)-[x0,y0])*s*8).astype(np.int32)],True,(0,0,255),1,cv2.LINE_AA,3)
for x in range(x0-x0%10+10,x0+w,10): b=x%50==0;cv2.line(j,(int((x-x0)*s),0),(int((x-x0)*s),j.shape[0]),(0,255,255) if b else (120,160,0),1);b and cv2.putText(j,str(x),(int((x-x0)*s)+2,12),0,.45,(0,0,255),1)
for y in range(y0-y0%10+10,y0+h,10): b=y%50==0;cv2.line(j,(0,int((y-y0)*s)),(j.shape[1],int((y-y0)*s)),(0,255,255) if b else (120,160,0),1);b and cv2.putText(j,str(y),(2,int((y-y0)*s)-2),0,.45,(0,0,255),1)
cv2.imwrite(O,j,[1,93])
