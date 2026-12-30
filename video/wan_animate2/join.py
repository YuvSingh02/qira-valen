"""join.py PART1_FRAMES INDEX PART2_FRAMES COUNT OUT : one clip from two sections that share picture INDEX. Light is evened out with the still wall as measure (slow changes and the step at the join only)."""
import cv2,sys,os,numpy as np
A,J,B,N,O=sys.argv[1:];J,N=int(J),int(N);os.makedirs(O,exist_ok=True);rd=lambda d,k:cv2.imread(f'{d}/f_{k+1:05d}_.png').astype(np.float32);F=[rd(A,k) for k in range(J+1)]+[rd(B,k) for k in range(1,N-J)];h,w=F[0].shape[:2]
P=[(slice(int(.03*h),int(.13*h)),slice(int(.72*w),int(.97*w))),(slice(int(.03*h),int(.13*h)),slice(int(.05*w),int(.18*w)))];wall=np.array([np.mean([np.median(f[p].reshape(-1,3),0) for p in P],0) for f in F]);b0=rd(B,0)
print('shared picture: mean difference',round(float(np.abs(b0-F[J]).mean()),2),'| wall before join',wall[J].round(1).tolist(),'after',wall[J+1].round(1).tolist())
def slow(x,s=9):
    k=np.exp(-np.arange(-3*s,3*s+1)**2/(2*s*s));k/=k.sum();return np.stack([np.convolve(np.pad(x[:,c],3*s,'edge'),k,'valid') for c in range(3)],1)
S=np.vstack([slow(wall[:J+1]),slow(wall[J+1:])]);T=np.median(wall[:J+1],0);G=np.clip(T/S,.93,1.07);print('light correction percent min/max',((G-1)*100).min(0).round(2).tolist(),((G-1)*100).max(0).round(2).tolist())
for k,f in enumerate(F): cv2.imwrite(f'{O}/f_{k+1:05d}_.png',np.clip(f*G[k],0,255).round().astype(np.uint8))
n=np.array([np.mean([np.median((f*G[k])[p].reshape(-1,3),0) for p in P]) for k,f in enumerate(F)]);print('wall after correction: range',round(float(n.min()),1),round(float(n.max()),1));print('JOIN_OK',len(F))
