"""Finger placement: find wrist and finger angles so the skin of the finger pads rests on given points of the glasses."""
import numpy as np,pickle
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
P=np.load('base.npz')['P'];W=pickle.load(open('w.pkl','rb'));B=pickle.load(open('b.pkl','rb'))
RM={k:np.array(v[2]) for k,v in B.items()};hd=lambda b:np.array(B[b][0]);tl=lambda b:np.array(B[b][1]);un=lambda v:v/np.linalg.norm(v)
def setup(s):
    H={}
    for f in range(1,6):
        n=[f'finger{f}-{j}.{s}' for j in (1,2,3)];d=[un(tl(x)-hd(x)) for x in n];a=un(np.cross(d[0],d[2]));H[f]=dict(n=n,axis=a,d=d)
    # finger flexion axes made consistent with the index-to-little line
    line=un(hd(H[5]['n'][0])-hd(H[2]['n'][0]))
    for f in range(2,6):
        a=H[f]['axis'];a=line*np.sign(a@line);a=un(a-(a@H[f]['d'][0])*H[f]['d'][0]);H[f]['axis']=un(.5*a+.5*H[f]['axis']*np.sign(a@H[f]['axis']))
    for f in range(1,6):
        L=H[f]['n'][2];w=dict(W[L]);ids=np.array([i for i,x in w.items() if x>.45]);pal=np.cross(H[f]['axis'],H[f]['d'][2]);h,t=hd(L),tl(L);ln=np.linalg.norm(t-h);u=(P[ids]-h)@H[f]['d'][2]/ln;lat=np.abs((P[ids]-h)@H[f]['axis'])
        sc=(P[ids]-h)@pal-3*np.abs(u-.62)*ln*.25-.6*lat;H[f]['pad']=P[ids[np.argmax(sc)]];H[f]['pal']=pal
    return H
LIM={1:[(-.5,.7),(-.6,.6),(-.5,.5),(-.15,.9),(-.25,1.1)],2:[(-.25,1.45),(-.22,.22),(0,1.7),(0,1.1)]}
def chain(s,H,x,Wm):
    """x: thumb(5) + 4 fingers(4 each) -> pose matrices of the finger bones for wrist matrix Wm; also local bases"""
    out={};bas={};inv=lambda M:np.linalg.inv(M);k=0;wr=f'wrist.{s}'
    for f in range(1,6):
        v=x[k:k+(5 if f==1 else 4)];k+=len(v);par=wr;M=Wm
        if f>1: mc=f'metacarpal{f-1}.{s}';M=M@inv(RM[wr])@RM[mc];par=mc
        for j,b in enumerate(H[f]['n']):
            R=RM[b][:3,:3];ax=H[f]['axis'];d=H[f]['d'][j]
            if f==1: r=(Ro.from_rotvec(R.T@(ax*v[0]))*Ro.from_rotvec(R.T@(np.cross(ax,d)*v[1]))*Ro.from_rotvec(R.T@(d*v[2]))) if j==0 else Ro.from_rotvec(R.T@(ax*v[2+j]))
            else: r=Ro.from_rotvec(R.T@(ax*v[0]))*Ro.from_rotvec(R.T@(np.cross(ax,d)*v[1])) if j==0 else Ro.from_rotvec(R.T@(ax*v[1+j]))
            m=np.eye(4);m[:3,:3]=r.as_matrix();M=M@inv(RM[par])@RM[b]@m;out[b]=M;bas[b]=r.as_quat()[[3,0,1,2]];par=b
    return out,bas
def solve(s,targets,wpos,wdir,curl,seed=0,wback=None):
    """targets {finger:(point,outward normal,weight)}; wpos rough wrist position; wdir direction wrist->knuckles; curl prior"""
    H=setup(s);wr=f'wrist.{s}';R0=RM[wr][:3,:3];kn=hd(H[3]['n'][0])-hd(wr);kl=R0.T@un(kn);sg=1 if s=='L' else -1
    lo=[a for a,_ in LIM[1]]+[a for _ in range(4) for a,_ in LIM[2]];hi=[b for _,b in LIM[1]]+[b for _ in range(4) for _,b in LIM[2]]
    pr=np.array([0.1,0,0,.25,.3]+[c for f in curl for c in (f[0],0,f[1],f[2])])
    palm=R0.T@un(np.cross(H[3]['axis'],kn))
    def wm(y): M=np.eye(4);M[:3,:3]=Ro.from_rotvec(y[3:6]).as_matrix()@R0;M[:3,3]=y[:3];return M
    def res(y):
        Wm=wm(y);o,_=chain(s,H,y[6:],Wm);r=[]
        for f,(p,n,w) in targets.items():
            b=H[f]['n'][2];T=o[b]@np.linalg.inv(RM[b]);q=T[:3,:3]@H[f]['pad']+T[:3,3];pl=T[:3,:3]@H[f]['pal'];r+=list((q-p)*900*w)+list(np.cross(pl,-n)*1.1*w)+[(1-pl@-n)*.9*w]
        r+=list((y[:3]-wpos)*22);r+=list((Wm[:3,:3]@kl-un(wdir))*1.0)
        if wback is not None: r+=list((Wm[:3,:3]@palm-un(wback))*.8)
        r+=list((y[6:]-pr)*np.array([.35,.5,.8,.35,.35]+[.55,2.2,.45,.6]*4))
        # neighbouring fingers stay side by side (curl similar to neighbour)
        c=y[11:].reshape(4,4);r+=list((c[1:,0]-c[:-1,0])*.5)+list((c[1:,2]-c[:-1,2])*.35)
        return np.array(r)
    best=None;rng=np.random.default_rng(seed)
    a0=R0@kl;v=np.cross(a0,un(wdir));q0=Ro.align_vectors(np.array([wdir/np.linalg.norm(wdir)]+([un(wback)] if wback is not None else [])),np.array([a0]+([R0@palm] if wback is not None else [])))[0]
    for t in range(6):
        y0=np.concatenate([wpos,(q0*Ro.from_rotvec(rng.normal(0,.25 if t else 0,3))).as_rotvec(),np.clip(pr,np.array(lo)+.01,np.array(hi)-.01)])
        z=least_squares(res,y0,bounds=([-9]*3+[-7]*3+lo,[9]*3+[7]*3+hi),max_nfev=120)
        if best is None or z.cost<best.cost: best=z
    y=best.x;o,bas=chain(s,H,y[6:],wm(y));err={}
    for f,(p,n,w) in targets.items(): b=H[f]['n'][2];T=o[b]@np.linalg.inv(RM[b]);err[f]=(round(float(np.linalg.norm(T[:3,:3]@H[f]['pad']+T[:3,3]-p)*1000),2),round(float(np.degrees(np.arccos(np.clip((T[:3,:3]@H[f]['pal'])@-n,-1,1))))))
    return wm(y),bas,err,best.cost,y,o
