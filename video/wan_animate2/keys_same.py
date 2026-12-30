"""keys_same.py OLD_FINISHED_FRAMES NEW_FRAMES OUT.json FRAME,FRAME,... [LENS_MIX SHINE] : glasses outline from a finished clip of the same timing. LENS_MIX and SHINE = how much the finishing covers the lens, and how strong the window highlight is, during the turn."""
import json,subprocess,sys
from pathlib import Path
A,B,O,F=sys.argv[1:5];mx,sh=(sys.argv[5:7]+['.88','1.6'])[:2] if len(sys.argv)>5 else ('.88','1.6');n=len(json.load(open(A+'/track.json'))['front'])
subprocess.run([sys.executable,'-B',str(Path(__file__).parent/'keys_transfer.py'),A,A+'/track.json',B,str(n),O,','.join(f'{k}:{k}' for k in F.split(','))],check=True)
K=json.load(open(O));K.update(hands_until_s=4.3,arms_s=[[0,2.1,.2],[6.2,9.2,.35]],lens_mix_s=[[0,1],[6.4,1],[7.1,float(mx)],[8.5,float(mx)],[9.1,1]],shine_s=[[0,1],[6.4,1],[7.1,float(sh)],[8.5,float(sh)],[9.1,1]]);json.dump(K,open(O,'w'))
