"""rife.py FRAMES_DIR OUT_DIR COUNT [PORT] : twice the frame rate with RIFE 4.26 in ComfyUI (official node). Original pictures stay as they are at the even positions."""
import json,sys,time,shutil,urllib.request as u,subprocess
from pathlib import Path
D,O,N=Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]);S='http://127.0.0.1:'+(sys.argv[4] if len(sys.argv)>4 else '8402');W=Path('/workspace/wa2/base');I=W/'input'/'rife_in.mkv'
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',str(D/'f_%05d_.png'),'-frames:v',str(N),'-c:v','ffv1','-pix_fmt','bgr0',str(I)],check=True)
call=lambda p,d=None:json.load(u.urlopen(u.Request(S+p,json.dumps(d).encode() if d else None,{'Content-Type':'application/json'})));pre='rife_'+D.name+'_'+str(int(time.time()))
g={'v':('LoadVideo',dict(file=I.name)),'c':('GetVideoComponents',dict(video=['v',0])),'m':('FrameInterpolationModelLoader',dict(model_name='rife_v4.26.safetensors')),'i':('FrameInterpolate',dict(interp_model=['m',0],images=['c',0],multiplier=2)),'s':('SaveImage',dict(images=['i',0],filename_prefix=pre+'/f'))}
t=time.time();p=call('/prompt',{'prompt':{k:dict(class_type=c,inputs=i) for k,(c,i) in g.items()}})['prompt_id']
while not (r:=call(f'/history/{p}')): time.sleep(.5)
st=r[p]['status'];assert st['status_str']=='success',json.dumps(st)[-1500:]
if O.exists(): shutil.rmtree(O)
shutil.move(W/'output'/pre,O);n=len(list(O.glob('*.png')));print('RIFE_DONE frames',n,round(time.time()-t,1),'s')
