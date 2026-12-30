"""refs.py PLATE [ids] : start photo jobs, one per outfit stage and framing, on the one terrace plate"""
import cv2,numpy as np,json,sys
P='/workspace/wa2/grwm/';pl=cv2.imread(sys.argv[1]);ids=sys.argv[2].split(',') if len(sys.argv)>2 else None;close=cv2.resize(pl[0:853,192:672],(864,1536),interpolation=cv2.INTER_CUBIC);cv2.imwrite(P+'plate_full.png',pl);cv2.imwrite(P+'plate_close.png',close)
A='Q1r4V4l3n, a 25-year-old woman with hazel-green eyes and dark brown hair in a high messy bun with soft curtain bangs and a few loose strands.'
T=' Light natural freckles, real skin texture. Setting: the weathered timber deck of a mountain chalet in Aspen in winter, a brown wooden railing with snow on it, bare white aspen trunks with dark marks, firs, snow-covered mountains, clear soft morning sun. Natural unretouched smartphone photo, true colours, 50mm, locked camera.'
FU=' Full-body vertical photo from head to feet, ';CL=' Vertical photo from the hips up, '
ivory='a plain ivory fine-ribbed long-sleeved cotton top with a round neck';br='chocolate-brown high-waisted slim snow trousers';bo='cream padded snow boots with thick black soles';kn='a cream ribbed wool turtleneck sweater';ja='a cropped cherry-red puffer jacket with a few wide horizontal quilted panels and a high collar, zipped up almost to the top, a cream ribbed turtleneck visible at the neck'
mu='cream faux-fur earmuffs with a slim plain black headband (two round cream fur cups, the headband itself is thin smooth black plastic without fur)';gl='slim black rectangular sunglasses with dark lenses that hide her eyes';ba=' Bare hands with natural fingers.';no=' No sunglasses, eyes open.';sm=' looking into the camera, lips closed in a slight smile.'
D=dict(s01=(FU+'she stands on the dry bare weathered boards with her arms wrapped tightly around herself, shivering, shoulders raised, head tilted, dry amused look into the camera, lips closed. She wears '+ivory+', soft grey jersey lounge shorts to the middle of the thigh and thick oatmeal wool socks, no shoes.'+ba),
s02=(CL+'she holds up a pair of '+br+' by the waistband with both hands in front of her chest, the trousers hang down flat and empty towards the camera, she looks over them,'+sm+' She wears '+ivory+'.'+ba),
s04=(FU+'she stands with feet apart and weight on one leg, both hands on her hips,'+sm+' She wears '+ivory+' tucked into '+br+' with narrow straight legs down to the ankles and thick oatmeal wool socks, no shoes.'+ba),
s05=(CL+'she holds up two '+bo+', one boot in each hand by the top of its shaft, left and right in front of her shoulders, soles down,'+sm+' She wears '+ivory+' tucked into '+br+'.'+ba),
s06=(FU+'she stands with feet apart, arms relaxed at her sides,'+sm+' She wears '+ivory+' tucked into '+br+' tucked into '+bo+'.'+ba),
s08=(CL+'she holds the high neck of her sweater with both hands and pulls it up towards her chin,'+sm+' She wears '+kn+' and '+br+'.'+ba),
s09=(FU+'she stands with feet apart, both hands on her hips,'+sm+' She wears '+kn+' tucked into '+br+' tucked into '+bo+'.'+ba),
s10=(CL+'she holds up an empty cropped cherry-red puffer jacket with a few wide horizontal quilted panels and a high collar by its shoulders with both hands in front of her chest, the jacket hangs towards the camera with its sleeves down,'+sm+' She wears '+kn+'.'+ba),
s11=(FU+'she stands with feet apart, arms relaxed at her sides,'+sm+' She wears '+ja+', '+br+' tucked into '+bo+', the whole boot above the sole is cream quilted fabric. Nothing on her head.'+ba),
s13=(CL+'she holds '+mu+' with both hands in front of her chest, one furry cup in each hand,'+sm+' She wears '+ja+'. Nothing on her head.'+ba),
s14=(CL+'she wears '+mu+', both hands lightly touch the two fur cups on her ears,'+sm+' She wears '+ja+', and '+br+'.'+ba+no),
s15=(FU+'she turns to her left, body and face in three-quarter view, looking past the camera, lips closed. She wears '+mu+', '+ja+', '+br+' tucked into '+bo+', arms at her sides.'+ba+no),
s16=(FU+'she turns back, body and face in three-quarter view, looking towards the camera, lips closed. She wears '+mu+', '+ja+', '+br+' tucked into '+bo+', arms at her sides.'+ba+no),
s17=(CL+'she holds up a pair of slim black rectangular sunglasses beside her shoulder with her right hand, the glasses face the camera, her other arm hangs down,'+sm+' She wears '+mu+' '+ja+' and '+br+'.'+ba+' Nothing on her eyes.'),
s18=(CL+'she stands with a small tilt of the head, arms down, lips closed in a one-sided confident smirk. She wears '+gl+', '+mu+' '+ja+' and '+br+'.'),
s19=(FU+'she stands with feet apart, arms relaxed at her sides, lips closed in a slight smirk. She wears '+gl+', '+mu+', '+ja+', '+br+' tucked into '+bo+'.'+ba),
s20=(CL+'she holds a small heap of fresh snow on her two open palms just below her chin, about to blow it at the camera, lips closed. She wears '+gl+', '+mu+' '+ja+' and '+br+'.'+ba))
C={'s02','s05','s08','s10','s13','s14','s17','s18','s20'};J=[];n=0
for k,t in D.items():
    n+=1
    if ids and k not in ids: continue
    b=close if k in C else pl;a=cv2.imread(f'/workspace/sg/reel/ref/{k}.png',-1);al=a[...,3:].astype(np.float32)/255;i=(a[...,:3]*al+b*(1-al)).round().astype(np.uint8);z=1.6 if k in C else 1
    m=(al[...,0]>.05).astype(np.uint8)*255;q=int(56*z)|1;d=cv2.dilate(m,cv2.getStructuringElement(2,(q,q)));top=m.copy();top[int((.34 if k in C else .2)*1536):]=0;q=int(110*z)|1;d=np.maximum(d,cv2.dilate(top,cv2.getStructuringElement(2,(q,q))))
    if k not in C: ys=np.where(m.any(1))[0][0];hx=int(np.where(m[ys+60])[0].mean());cv2.ellipse(d,(hx,ys+40),(135,215),0,0,360,255,-1);xs=np.where(m[1150:].any(0))[0];d[1230:1530,max(0,xs[0]-95):xs[-1]+95]=255
    cv2.imwrite(P+f'ref_{k}_i.png',i);cv2.imwrite(P+f'ref_{k}_m.png',d);J.append(dict(id=k,init=P+f'ref_{k}_i.png',mask=P+f'ref_{k}_m.png',base=P+('plate_close.png' if k in C else 'plate_full.png'),prompt=A+t+T,seeds=[(990000+n*10+j+(700 if k in('s01','s11','s15','s16') else 500 if k in('s10','s13') or k>='s14' else 0)) for j in (1,2,3)],denoise=.82 if k in C else .70 if k in('s01','s15','s16') else .745,lora=.8,out=P+'refs'))
json.dump(J,open(P+'refs.json','w'),ensure_ascii=False,indent=1);print('REFS',len(J))
