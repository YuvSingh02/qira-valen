"""List of clips to compare."""
import json;from pathlib import Path;import sys
sys.path.insert(0,str(Path(__file__).parent));import check as K
O=Path('/workspace/wan_i2v/base/output/i2v');P=Path('/workspace/wan02_eval/out')
c={f'P02_{a}':dict(frames=str(P/f'{b}_p02_1500'),trim=0) for a,b in (('head_turn','V1_head_turn'),('walking','V2_walking'))}
for t in K.C['tests']:
    d=O/t['id']
    if len(list(d.glob('*.png')))==81: c['I2V_'+t['id'][3:]]=dict(frames=str(d),trim=3,source=str(K.src(t['source'])))
for v in c.values(): assert len(list(Path(v['frames']).glob('*.png')))==81,v
json.dump(c,open('/workspace/wan_i2v/clips.json','w'),indent=1);print(list(c))
