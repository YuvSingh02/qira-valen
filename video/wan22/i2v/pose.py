"""Body key points for every 4th frame (torchvision Keypoint R-CNN, CPU). Writes pose.json. Run with the ComfyUI Python; changes nothing there."""
import json,sys,os
os.environ['TORCH_HOME']='/workspace/wan_i2v/torch'
from pathlib import Path
import torch,numpy as np
from PIL import Image
from torchvision.models.detection import keypointrcnn_resnet50_fpn as K
torch.set_num_threads(16);m=K(weights='DEFAULT').eval();O=json.load(open('/workspace/wan_i2v/clips.json'));J=Path('/workspace/wan_i2v/pose.json');R=json.load(open(J)) if J.exists() else {}
N='nose leye reye lear rear lsh rsh lel rel lwr rwr lhip rhip lkn rkn lan ran'.split()
for c,v in O.items():
    if c in R: continue
    F=sorted(Path(v['frames']).glob('*.png'));R[c]=[]
    for k in range(0,len(F),4):
        x=torch.from_numpy(np.array(Image.open(F[k]).convert('RGB'))).permute(2,0,1).float()/255
        with torch.no_grad(): r=m([x])[0]
        if not len(r['scores']): R[c].append((k,None));continue
        i=int(torch.argmax((r['boxes'][:,2]-r['boxes'][:,0])*(r['boxes'][:,3]-r['boxes'][:,1])*(r['scores']>.7)))
        R[c].append((k,dict(box=r['boxes'][i].tolist(),people=int((r['scores']>.7).sum()),**{n:[round(float(a),1) for a in r['keypoints'][i][j][:2]]+[round(float(r['keypoints_scores'][i][j]),1)] for j,n in enumerate(N)})))
    print(c,len(R[c]),flush=True)
json.dump(R,open('/workspace/wan_i2v/pose.json','w'));print('POSE_OK')
