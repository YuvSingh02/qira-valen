"""keys_transfer.py OLD_FRAMES OLD_TRACK.json NEW_FRAMES NEW_N OUT.json [OLD:NEW,...] : carry the marked glasses outline from a finished clip to a new clip of the same movement (any size, any frame rate). Same moment in both clips, then an affine fit on the picture."""
import cv2,json,sys,numpy as np
cv2.setNumThreads(4);PR=[tuple(map(int,x.split(':'))) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else None;A,TJ,B,N,O=sys.argv[1:6];N=int(N);T=json.load(open(TJ));n=len(T['front']);E=N/n;K=[]
for k,m in (PR or [(k,int(round(k*E))) for k in (4,28,44,52,60,68,76,84,96,112)]):
    b=cv2.imread(f'{B}/f_{m+1:05d}_.png');a=cv2.imread(f'{A}/f_{k+1:05d}_.png');H,W=b.shape[:2];s=np.array([W/a.shape[1],H/a.shape[0]]);a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);Z=W/480
    ga,gb=(cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(0,0),1.5*Z).astype(np.float32) for x in (a,b));F=np.array(T['front'][k])*s;c=np.zeros((H,W),np.uint8);cv2.fillConvexPoly(c,cv2.convexHull(F.astype(np.int32)),255);c=cv2.dilate(c,np.ones((int(7*Z)|1,)*2,np.uint8));best=(0,None)
    # only the frame and its rim count: lens surfaces show other reflections in every clip
    e=np.zeros((H,W),np.uint8);[cv2.fillPoly(e,[(np.array(L[k])*s).astype(np.int32)],255) for L in T['lenses']];c[cv2.erode(e,np.ones((int(3*Z)|1,)*2,np.uint8))>0]=0
    for dy in (0,-8,8,-16,16):
        try: r=cv2.findTransformECC(ga,gb,np.array([[1,0,0],[0,1,dy*Z]],np.float32),cv2.MOTION_AFFINE,(3,80,1e-5),c,5)
        except cv2.error: continue
        if r[0]>best[0]: best=r
        if best[0]>.96: break
    M=best[1];t=lambda P:cv2.transform((np.array(P)*s)[None].astype(np.float32),M)[0].round(2).tolist();print('key',k,'->',m,'fit',round(best[0],3),'shift px',np.round(M[:,2],1).tolist());K.append(dict(frame=m,front=t(T['front'][k]),hinge=t(T['hinge'][k]),lenses=[t(L[k]) for L in T['lenses']]))
json.dump(dict(hands_until=108,hands_until_s=4.1,arms_s=[[0,2.1,.2]],frames=K),open(O,'w'));print('KEYS_OK')
