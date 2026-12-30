"""minimal BVH reader: joint names, parents, offsets, world rotations and positions (Y up, as stored)"""
import numpy as np
def rot(ax,a):
    c,s=np.cos(a),np.sin(a);o=np.zeros(a.shape);i=o+1
    M={'X':[[i,o,o],[o,c,-s],[o,s,c]],'Y':[[c,o,s],[o,i,o],[-s,o,c]],'Z':[[c,-s,o],[s,c,o],[o,o,i]]}[ax];return np.moveaxis(np.array(M),-1,0)
def load(p):
    L=open(p).read().split('\n');J=[];st=[];i=0;end=False
    while not L[i].strip().startswith('MOTION'):
        t=L[i].split();i+=1
        if not t: continue
        if t[0] in('ROOT','JOINT'): J.append(dict(n=t[1],p=st[-1] if st else -1,ch=[]));cur=len(J)-1
        elif t[0]=='End': cur=-9
        elif t[0]=='{': st.append(cur)
        elif t[0]=='}': st.pop()
        elif t[0]=='OFFSET':
            if st[-1]!=-9: J[st[-1]]['o']=np.array([float(x) for x in t[1:4]])
            else: J[st[-2]]['end']=np.array([float(x) for x in t[1:4]])
        elif t[0]=='CHANNELS': J[st[-1]]['ch']=t[2:]
    n=int(L[i+1].split()[1]);dt=float(L[i+2].split()[2]);D=np.array([[float(x) for x in l.split()] for l in L[i+3:i+3+n] if l.strip()]);n=len(D);k=0;R=[];X=[]
    for j in J:
        r=np.tile(np.eye(3),(n,1,1));t=np.tile(j['o'],(n,1))
        for c in j['ch']:
            v=D[:,k];k+=1
            if 'position' in c: t[:,'XYZ'.index(c[0])]=v+(0 if j['p']<0 else j['o']['XYZ'.index(c[0])])
            else: r=r@rot(c[0],np.radians(v))
        if j['p']<0: R.append(r);X.append(t)
        else: q=j['p'];R.append(R[q]@r);X.append(X[q]+np.einsum('nij,nj->ni',R[q],t))
    return [j['n'] for j in J],[j['p'] for j in J],[j['o'] for j in J],np.array(R),np.array(X),dt,J
