import sys,cv2,numpy as np
from pathlib import Path
R=Path('/workspace/qira-valen');exec((R/'scripts/insta_v2/faces.py').read_text().split("\nref = ")[0]);W=Path('/workspace/wa2/start')
_,mf,me,_,_=face(next(Path('/workspace/hf/v2/hairstyle_references').glob('*original_wavy*.png')));bn=list(Path('/workspace/hf/v2/hairstyle_references').glob('*bun*.png'))
F=sorted(W.glob(sys.argv[1]+'_*.png'));L=[(cv2.imread('/workspace/sg/frames/0001.png'),'blender',None)]+[(cv2.imread(str(p)),p.stem,p) for p in F];Z=np.full((720+200,len(L)*380,3),255,np.uint8)
for i,(a,t,p) in enumerate(L):
    d=''
    if p: _,f,e,how,h=face(p);d='' if e is None else f' {how} {np.linalg.norm(e-me):.2f}'
    Z[24:24+668,i*380:i*380+376]=cv2.resize(a,(376,668),interpolation=cv2.INTER_AREA);cv2.putText(Z,t+d,(i*380+4,17),0,.5,(0,0,0),1,cv2.LINE_AA);H,Wd=a.shape[:2];c=a[int(.58*H):int(.71*H),int(.03*Wd):int(.97*Wd)];Z[700:700+int(376*c.shape[0]/c.shape[1]),i*380:i*380+376]=cv2.resize(c,(376,int(376*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_AREA)
cv2.imwrite(str(W/'sheet.jpg'),Z,[1,92]);print('SHEET_OK')
