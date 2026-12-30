"""Cheek-to-cheek crops at one face scale: V2 master, start photos, start/middle/end of each clip and Pilot 02."""
import json,sys
from pathlib import Path
import cv2,numpy as np
R=Path('/workspace/qira-valen');exec((R/'scripts/insta_v2/faces.py').read_text().split("\nref = ")[0])
W=Path('/workspace/wan_i2v');C=json.load(open(W/'clips.json'));up=lambda f:cv2.resize(f[110:340,75:265],(380,460),interpolation=cv2.INTER_CUBIC)
_,mf,_,_,_=face(next(Path('/workspace/hf/v2/hairstyle_references').glob('*original_wavy*.png')));rows=[]
for c,ks in (('P02_head_turn',(0,16,66,80)),('I2V_head_turn',(4,8,66,80)),('I2V_natural_movement',(4,26,54,80))):
    if c not in C: continue
    fr=sorted(Path(C[c]['frames']).glob('*.png'));t=[('V2 master',mf)]
    if C[c].get('source'): t.append(('start photo',face(C[c]['source'])[1]))
    t+=[(f'{c} f{k}',face(fr[k])[1]) for k in ks]
    row=np.full((490,6*384,3),255,np.uint8)
    for i,(n,f) in enumerate(t[:6]):
        if f is not None: row[28:488,i*384:i*384+380]=up(f)
        cv2.putText(row,n,(i*384+4,20),0,.55,(0,0,0),1,cv2.LINE_AA)
    rows.append(row)
cv2.imwrite(str(W/'review/skin.jpg'),np.vstack(rows),[1,92]);print('SKIN_OK')
