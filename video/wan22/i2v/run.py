"""Generate the three approved clips, one attempt each, Mick-style setup, no character LoRA. Refuses to start a clip that could pass the cost limit."""
import json,time,subprocess,sys,urllib.request as u
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));import check as K
W=Path('/workspace/wan_i2v');O=W/'base/output/i2v';T0=float((W/'t0').read_text());LIMIT=1.50;RATE=.662
call=lambda p,d=None:json.load(u.urlopen(u.Request(K.S+p,json.dumps(d).encode() if d else None,{'Content-Type':'application/json'})))
spent=lambda:(time.time()-T0)/3600*RATE
(W/'sent').mkdir(exist_ok=True);last=20*60;rep=[]
for t in K.C['tests']:
    if spent()+last/3600*RATE+.20>LIMIT: print('STOPPED before',t['id'],'limit',round(spent(),2),flush=True);break
    g=K.graph(t,'mick');g['frames']={'class_type':'SaveImage','inputs':{'images':['dec',0],'filename_prefix':f"i2v/{t['id']}/f"}}
    json.dump(g,open(W/'sent'/f"{t['id']}.json",'w'),indent=1,ensure_ascii=False);s=time.time();p=call('/prompt',{'prompt':g})['prompt_id'];peak=0
    while not (r:=call(f'/history/{p}')):
        peak=max(peak,int(subprocess.run('nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits',shell=True,capture_output=True,text=True).stdout));time.sleep(3)
    st=r[p]['status'];last=time.time()-s;n=len(list((O/t['id']).glob('*.png')));rep.append(dict(id=t['id'],seed=t['seed'],seconds=round(last),peak_mib=peak,frames=n,status=st['status_str']))
    json.dump(rep,open(W/'runs.json','w'),indent=1);print(rep[-1],'spent',round(spent(),2),flush=True)
    if st['status_str']!='success': print(json.dumps(st)[-1500:]);break
    (W/'final').mkdir(exist_ok=True)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','16','-start_number','4','-i',str(O/t['id']/'f_%05d_.png'),'-c:v','libx264','-crf','10','-preset','slow','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-movflags','+faststart',str(W/'final'/f"{t['id']}.mp4")],check=True)
print('RUN_DONE',flush=True)
