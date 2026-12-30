"""outline_sheet.py RAW FINISHED OUT.jpg K,K,... : outline as tracked beside the finished picture, around the glasses."""
import cv2,json,sys,numpy as np
R,F,O,K=sys.argv[1:5];T=json.load(open(F+'/track.json'));o=[]
for k in map(int,K.split(',')):
    c=np.array(T['front'][k]).mean(0).astype(int);x0,y0=max(0,c[0]-155),max(0,c[1]-62);a,b=(cv2.imread(f'{d}/f_{k+1:05d}_.png') for d in (R,F));s=2
    q=[cv2.resize(x[y0:y0+124,x0:x0+310],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC) for x in (a,b)];q[0]=(255*(q[0]/255.)**.6).astype(np.uint8)
    for L in T['lenses']: cv2.polylines(q[0],[((np.array(L[k])-[x0,y0])*s*8).astype(np.int32)],True,(0,0,255),1,cv2.LINE_AA,3)
    cv2.putText(q[0],str(k),(5,20),0,.7,(0,0,255),2);o.append(np.vstack(q))
o+=[np.zeros_like(o[0])]*(-len(o)%4);cv2.imwrite(O,np.vstack([np.hstack(o[i:i+4]) for i in range(0,len(o),4)]),[1,90])
