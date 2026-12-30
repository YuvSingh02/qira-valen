"""Follow the front of the glasses through the clip: affine per frame, started from the known Blender motion, refined on the picture."""
import cv2,json,sys,numpy as np
cv2.setNumThreads(4)
D=sys.argv[1];J=json.load(open(sys.argv[2]));N=len(J);I=[cv2.imread(f'{D}/f_{k+1:05d}_.png') for k in range(N)];Z=I[0].shape[1]/480;g=[cv2.GaussianBlur(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(0,0),Z).astype(np.float32) for i in I]
C={k:np.array(J[str(k)],np.float32) for k in range(N)}
def simi(A,B):
    a,b=A.mean(0),B.mean(0);H=(A-a).T@(B-b);U,S,V=np.linalg.svd(H);R=V.T@U.T;s=S.sum()/((A-a)**2).sum();M=np.zeros((2,3),np.float32);M[:,:2]=s*R;M[:,2]=b-s*R@a;return M
h=lambda M:np.vstack([M,[0,0,1]]).astype(np.float64)
def box(k,Q):  # hull of the front in frame k from corner estimate
    m=np.zeros(g[0].shape,np.uint8);cv2.fillConvexPoly(m,cv2.convexHull(Q.astype(np.int32)),255);return m
def refine(kr,k,Mi,Qr,lens=None):  # only the neighbourhood of the glasses
    q=np.vstack([Qr,cv2.transform(Qr[None].astype(np.float32),Mi.astype(np.float32))[0]]);x0,y0=np.maximum(np.floor(q.min(0)-14*Z),0).astype(int);x1,y1=np.ceil(q.max(0)+14*Z).astype(int);s=(slice(y0,y1),slice(x0,x1));o=np.array([x0,y0],float)
    Y=Mi.astype(np.float64).copy();Y[:,2]+=Y[:,:2]@o-o;m=cv2.dilate(box(kr,Qr),np.ones((int(5*Z)|1,)*2 if lens is not None else (5,5),np.uint8))
    if lens is not None: e=np.zeros_like(m);[cv2.fillPoly(e,[np.array(L).astype(np.int32)],255) for L in lens];m[cv2.erode(e,np.ones((int(3*Z)|1,)*2,np.uint8))>0]=0  # rim only, not the reflections
    m=m[s].copy()
    try: cc,V=cv2.findTransformECC(g[kr][s].copy(),g[k][s].copy(),Y.astype(np.float32),cv2.MOTION_AFFINE,(3,40,1e-4),m,5);V=V.astype(np.float64);V[:,2]+=o-V[:,:2]@o;return cc,V.astype(np.float32)
    except cv2.error: return 0,Mi.astype(np.float32)
def run(Q0,k0,lo=0,hi=10**6,lens=None):
    """Q0: front quad in frame k0; returns affine from k0 to every frame lo..hi"""
    T={k0:np.eye(3)};cc={k0:1.}
    for rng in (range(k0+1,min(N,hi+1)),range(k0-1,max(lo,0)-1,-1)):
        for k in rng:
            p=k-1 if k>k0 else k+1;Mi=simi(C[p],C[k])
            # Blender runs in its own picture position: use only the step
            q=cv2.transform(Q0[None],T[p][:2])[0];d=C[k].mean(0)-C[p].mean(0);Mi=np.array([[1,0,d[0]],[0,1,d[1]]],np.float32)
            c,W=refine(p,k,Mi,q);A=h(W)@T[p]
            c2,W2=refine(k0,k,A[:2],Q0,lens)
            if c2>(.93 if lens is None else .70): A=h(W2)
            if lens is not None: c=c2
            T[k]=A;cc[k]=round(c,3)
    return T,cc

def run_rim(Q0,k0,lo,hi,lens):
    """as run, but every frame is matched directly to the marked frame on the rim of the glasses, starting from the Blender movement; results that leave that movement are refused"""
    c0=Q0.mean(0);T={k0:np.eye(3)};cc={k0:1.}
    def pred(k):  # similarity of the Blender glasses from k0 to k, applied around the centre of the marked glasses
        S=simi(C[k0][:2+2],C[k][:4])[:, :2];d=C[k].mean(0)-C[k0].mean(0);M=np.eye(3);M[:2,:2]=S;M[:2,2]=c0+d-S@c0;return M
    pt=lambda M,P:(M[:2,:2]@P.T).T+M[:2,2]
    for rng in (range(k0+1,min(N,hi+1)),range(k0-1,max(lo,0)-1,-1)):
        off=np.eye(3)
        for k in rng:
            P=pred(k);best=(0,None)
            for O in ([off] if best[0]>.9 else [off]+[np.array([[1,0,x],[0,1,y],[0,0,1.]])@off for x,y in ((0,0),(0,6*Z),(0,-6*Z),(5*Z,0),(-5*Z,0))][1:]):
                A=O@P;c,W=refine(k0,k,A[:2],Q0,lens);W=h(W)
                if c>best[0] and np.abs(W[:2,:2]-P[:2,:2]).max()<.14 and np.abs(pt(W,Q0)-pt(off@P,Q0)).max()<16*Z: best=(c,W)
                if best[0]>.88: break
            if best[0]>.55: T[k]=best[1];off=best[1]@np.linalg.inv(P)
            else: T[k]=off@P
            cc[k]=round(float(best[0]),3)
    return T,cc
