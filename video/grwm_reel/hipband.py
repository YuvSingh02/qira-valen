"""hipband.py : Krea touch-up of the narrow band at the hips where the master trousers and the painted part meet (rows 1245-1405, low denoise). Everything else stays."""
import json,cv2,numpy as np,subprocess
P='/workspace/wa2/grwm/';V='/workspace/qira-valen/video/grwm_reel/';subprocess.run(['/workspace/facev/bin/python',V+'refsB.py','s13,s14,s17,s18,s20','2'],check=True);J=json.load(open(P+'refsB.json'));S=dict(s13='refsB_f/s13_995142',s14='refsB_f/s14_995161',s17='refsB_f/s17_995231',s18='refsB_p/s18_995241',s20='refsB_p/s20_995282');E=dict(s13=(210,653),s14=(190,656),s17=(213,656),s18=(211,661),s20=(200,629))
for j in J:
    l,r=E[j['id']];m=np.zeros((1536,864),np.uint8);cv2.rectangle(m,(l-55,1245),(r+55,1405),255,-1);m=cv2.GaussianBlur(m,(0,0),6);m=(m>90).astype(np.uint8)*255;cv2.imwrite(P+f"hip_{j['id']}_m.png",m);j.update(init=P+S[j['id']]+'.png',base=P+S[j['id']]+'.png',mask=P+f"hip_{j['id']}_m.png",denoise=.56,seeds=[996001,996002,996003],out=P+'refsB_h')
json.dump(J,open(P+'hip.json','w'),ensure_ascii=False,indent=1);print('HIPJOBS',len(J))
