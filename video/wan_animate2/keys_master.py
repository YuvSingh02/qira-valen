"""keys_master.py MARKS.json OUT.json [LENS_MIX SHINE] : one fully marked frame plus landmarks in other frames give the outline in every key frame (perspective fit). Tracking then uses the rim only."""
import cv2,json,sys,numpy as np
J=json.load(open(sys.argv[1]));mx,sh=map(float,(sys.argv[3:5]+['.88','1.6'])[:2] if len(sys.argv)>3 else ('.88','1.6'));M=J['master'];A=np.array(M['landmarks'],np.float32);F=[{k:M[k] for k in ('frame','front','hinge','lenses')}]
for k,B in J['frames'].items():
    ok=[i for i,b in enumerate(B) if b];B=np.array([B[i] for i in ok],np.float32);E=B.copy();H=np.eye(3)
    for _ in range(60):  # on a vertical edge only x counts, on a horizontal edge only y
        H,_m=cv2.findHomography(A[ok],E,0);q=cv2.perspectiveTransform(A[ok][None],H)[0];E=B.copy()
        for r,i in enumerate(ok):
            if i in (0,2,4,6): E[r,1]=q[r,1]
            if i in (1,3,5,7): E[r,0]=q[r,0]
    B=E;t=lambda P:cv2.perspectiveTransform(np.array(P,np.float32)[None],H)[0].round(2).tolist();e=np.linalg.norm(np.array(t(A[ok]))-B,axis=1);print('key',k,'landmark error px mean',e.mean().round(2),'max',e.max().round(2),'at',ok[int(e.argmax())]);F.append(dict(frame=int(k),front=t(M['front']),hinge=t(M['hinge']),lenses=[t(L) for L in M['lenses']]))
json.dump(dict(rim=1,hands_until=108,hands_until_s=4.3,arms_s=[[0,2.1,.2]],lens_mix_s=[[0,1],[6.4,1],[7.1,mx],[8.5,mx],[9.1,1]],shine_s=[[0,1],[6.4,1],[7.1,sh],[8.5,sh],[9.1,1]],frames=sorted(F,key=lambda q:q['frame'])),open(sys.argv[2],'w'));print('KEYS_OK')
