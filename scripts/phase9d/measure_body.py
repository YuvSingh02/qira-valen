#!/usr/bin/env python3
"""Garment-edge tracing on the benchmark sheets (720x960 panels). FR holds hand-set windows for panels where the automatic trace jumped to the arm. Always check the overlays."""
import cv2,numpy as np,json
D='./sheets/';K=3640/2576
# template edges (display px inside a panel): y, left, right
T=[(355,160,356),(385,157,358),(420,164,350),(450,168,342),(475,170,341),(505,152,354),(540,136,364),(575,126,371),(610,121,376),(640,121,379)]
ty=np.array([t[0] for t in T])*K-38;tl=np.array([t[1] for t in T])*K;tr=np.array([t[2] for t in T])*K
def seam(cost,c,w):
    n=len(c);C=np.full((n,2*w+1),1e9);B=np.zeros((n,2*w+1),int)
    for i in range(n):
        x=np.arange(c[i]-w,c[i]+w+1).clip(0,cost.shape[1]-1);e=cost[i,x]
        if i==0: C[0]=e;continue
        sh=c[i]-c[i-1]
        for j in range(2*w+1):
            q=j+sh;lo=max(0,q-2);hi=min(2*w,q+2)
            if lo>hi: continue
            k=np.arange(lo,hi+1);v=C[i-1,k]+0.6*abs(k-q);m=np.argmin(v);C[i,j]=v[m]+e[j];B[i,j]=k[m]
    j=int(np.argmin(C[-1]));o=[]
    for i in range(n-1,-1,-1): o.append(c[i]-w+j);j=B[i,j]
    return np.array(o[::-1])
FR={'C5':[(45,401),(120,394),(150,381),(200,371),(215,369),(290,412),(340,428),(400,434),(480,420)],'1|0.80':[(45,403),(120,393),(150,385),(200,378),(230,373),(300,396),(335,408),(440,421),(480,425)],'1|0.96':[(45,402),(120,391),(150,384),(200,378),(222,370),(300,407),(330,415),(440,430),(480,433)],'1|0.80+E':[(45,403),(120,396),(150,389),(200,381),(235,377),(300,408),(330,418),(440,440),(480,443)]}
def trace(p,w=20,fix=None):
    lab=cv2.cvtColor(cv2.GaussianBlur(p,(0,0),1.6),cv2.COLOR_BGR2LAB).astype(np.float32);g=np.sqrt(sum((np.roll(lab[...,i],-2,1)-np.roll(lab[...,i],2,1))**2*(1 if i==0 else 4) for i in range(3)))
    y=np.arange(int(ty[0]),int(ty[-1]));cost=-np.minimum(g[y],45)/45*4
    return y,seam(cost,np.interp(y,ty,tl).astype(int),w),(seam(cost,np.interp(y-420,[q[0] for q in fix],[q[1]+100 for q in fix]).astype(int),8) if fix else seam(cost,np.interp(y,ty,tr).astype(int),w))
arms=['C5','0.80','0.96','1.00','0.80+E'];res={}
for s in (1,2,3):
    im=cv2.imread(D+f'Qira_body_bench_seed{s}.jpg');vis=[]
    for i,a in enumerate(arms):
        p=im[38:998,i*728:i*728+720].copy();y,l,r=trace(p,fix=FR.get('C5' if a=='C5' else f'{s}|{a}'));W=np.convolve(r-l,np.ones(9)/9,'same');W[:5]=W[5];W[-5:]=W[-6]
        z=lambda a,b:(y>=a*K-38)&(y<=b*K-38)
        bust=W[z(362,410)].max();q=np.flatnonzero(z(440,500));wi=q[np.argmin(W[q])];waist=W[wi];hip=W[wi+145:wi+166].mean()
        res[f'{s}|{a}']=(bust,waist,hip,bust/waist,hip/waist)
        for yy,a1,b1 in zip(y,l,r): p[yy,a1-1:a1+2]=(0,0,255);p[yy,b1-1:b1+2]=(0,0,255)
        vis.append(p[420:900,100:600])
    cv2.imwrite(f'./tr{s}.jpg',np.hstack(vis))
for k,v in res.items(): print(k,'bust %d waist %d hip %d | B/W %.3f H/W %.3f'%v)
json.dump({k:[float(x) for x in v] for k,v in res.items()},open('./res.json','w'))
for a in arms:
    v=np.array([res[f'{s}|{a}'][3:] for s in (1,2,3)]);print(a,'mean',v.mean(0).round(3),'range',np.ptp(v,0).round(3))
