"""refsB.py [ids] [seeds] : Stage B start photos. Trousers and boots come as real pixels from two master photos (full: s09, close: s08); Krea only paints the part above, inside the mask."""
import cv2,numpy as np,json,sys
P='/workspace/wa2/grwm/';full=cv2.imread(P+'plate_full.png');close=cv2.imread(P+'plate_close.png');MF=cv2.imread(P+'refs_f/s09_990072.png');MC=cv2.imread(P+'refs_f/s08_990063.png');ids=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='all' else None;NS=int(sys.argv[2]) if len(sys.argv)>2 else 3;OFF=int(sys.argv[3]) if len(sys.argv)>3 else 0
A='Q1r4V4l3n, a 25-year-old woman with hazel-green eyes and dark brown hair in a high messy bun with soft curtain bangs and a few loose strands.'
T=' Light natural freckles, real skin texture. Setting: the weathered timber deck of a mountain chalet in Aspen in winter, a brown wooden railing with snow on it, bare white aspen trunks with dark marks, firs, snow-covered mountains, clear soft morning sun. Natural unretouched smartphone photo, true colours, 50mm, locked camera.'
FU=' Full-body vertical photo from head to feet, ';CL=' Vertical photo from the hips up, '
iv='a plain ivory fine-ribbed long-sleeved cotton top with a round neck';br='chocolate-brown high-waisted tailored cotton trousers with belt loops, a zip fly and slanted front pockets, woven fabric, not leggings';bo='mid-calf cream padded nylon pull-on snow boots without laces, smooth shaft with a few wide horizontal padded rows (no diamond pattern), thick black soles';kn='a cream ribbed wool turtleneck sweater';ja='a cropped cherry-red puffer jacket with a few wide horizontal quilted panels and a high collar, zipped up almost to the top, a cream ribbed turtleneck visible at the neck, the jacket hem ends exactly at the waistband of the trousers'
mu='cream faux-fur earmuffs with a slim plain black headband (two round cream fur cups, the headband itself is thin smooth black plastic without fur)';gl='slim black rectangular sunglasses with dark lenses that hide her eyes';ba=' Bare hands with natural fingers.';no=' No sunglasses, eyes open.';sm=' looking into the camera, lips closed in a slight smile.'
D=dict(h1=(CL+'she hugs herself tightly with both arms, hands on her upper arms, shoulders raised, freezing, wide eyes looking straight into the camera, lips pressed together. She wears '+iv+' and soft grey jersey lounge shorts.'+ba),
s02=(CL+'she holds up a pair of '+br+' by the waistband with both hands in front of her chest, the trousers hang down flat and empty towards the camera, belt loops, button and zip fly visible at the top, she looks over them,'+sm+' She wears '+iv+'.'+ba),
s05=(CL+'she holds up a pair of '+bo+', one boot in each hand, each with a tall quilted shaft, left and right in front of her shoulders, soles down,'+sm+' She wears '+iv+' tucked into '+br+'.'+ba),
s06=(FU+'she stands with feet apart, arms relaxed at her sides,'+sm+' She wears '+iv+' tucked into '+br+' tucked into '+bo+'.'+ba),
s10=(CL+'she holds up an empty cropped cherry-red puffer jacket with a few wide horizontal quilted panels and a high collar by its shoulders with both hands in front of her chest, the jacket hangs towards the camera with its sleeves down,'+sm+' She wears '+kn+' tucked into '+br+'.'+ba),
s11=(FU+'she stands with feet apart, arms relaxed at her sides,'+sm+' She wears '+ja+', '+br+' tucked into '+bo+'. Nothing on her head.'+ba),
s13=(CL+'she holds '+mu+' with both hands in front of her chest, one furry cup in each hand,'+sm+' She wears '+ja+', and '+br+'. Nothing on her head.'+ba),
s14=(CL+'she wears '+mu+', both hands lightly touch the two fur cups on her ears,'+sm+' She wears '+ja+', and '+br+'.'+ba+no),
s15=(FU+'she stands turned slightly to her left, face almost towards the camera,'+sm+' She wears '+mu+', '+ja+', '+br+' tucked into '+bo+', arms at her sides.'+ba+no),
s16=(FU+'she stands turned slightly to her right, face almost towards the camera,'+sm+' She wears '+mu+', '+ja+', '+br+' tucked into '+bo+', arms at her sides.'+ba+no),
s17=(CL+'she holds up a pair of slim black rectangular sunglasses beside her shoulder with her right hand, the glasses face the camera, her other arm hangs down,'+sm+' She wears '+mu+', '+ja+', and '+br+'.'+ba+' Nothing on her eyes.'),
s18=(CL+'she stands with arms down, face towards the camera, lips closed in a one-sided confident smirk. She wears '+gl+', '+mu+', '+ja+', and '+br+'.'),
s19=(FU+'she stands with feet apart, arms relaxed at her sides, lips closed in a slight smirk. She wears '+gl+', '+mu+', '+ja+', '+br+' tucked into '+bo+'.'+ba),
s20=(CL+'she holds a small heap of fresh snow on her two open palms just below her chin, about to blow it at the camera, lips closed. She wears '+gl+', '+mu+', '+ja+', and '+br+'.'+ba))
CS={'h1','s02','s05','s10','s13','s14','s17','s18','s20'};UP={'s06','s11','s19','s13','s14','s17','s18','s20','s05','s10'};JK={'s13','s14','s17','s18','s20'};J=[]
def legs():  # trousers of the close master, cut out
    l=MC.astype(np.float32).mean(2);k=((l<88)&(MC[...,2].astype(int)-MC[...,0]>4)).astype(np.uint8);k[:1205]=0;k[:, :150]=0;k[:,720:]=0;k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((9,9)));k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((25,25)));n,lb,st,_=cv2.connectedComponentsWithStats(k);i=1+int(np.argmax(st[1:,4]));return (lb==i).astype(np.float32),st[i]
TM,ST=legs();print('trousers',ST)
for n,(k,t) in enumerate(D.items(),1):
    if ids and k not in ids: continue
    c=k in CS;b=(close if c else full).copy();a=cv2.imread(f'/workspace/sg/reelB/ref/{k}.png',-1);al=(a[...,3]>60);ys=np.where(al[:,380:484].any(1))[0];yh=int(ys[-1])
    if k in UP:
        if c:
            y0=ST[1];top=y0 if k not in JK else yh-34;s=(1536-top)/(1536-y0);M=np.float32([[1,0,0],[0,s,top-s*y0]]);m=cv2.GaussianBlur(cv2.warpAffine(TM,M,(864,1536)),(0,0),1.2)[...,None];b=(b*(1-m)+cv2.warpAffine(MC,M,(864,1536),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*m).clip(0,255).astype(np.uint8)
        else: b[690:]=MF[690:]
    q=a[...,3:].astype(np.float32)/255
    if k in('s05','s10'): z=np.clip((ST[1]+8-np.arange(1536))/10,0,1)[:,None,None];q=q*z   # her own trousers from the master
    i=(a[...,:3]*q+b*(1-q)).round().astype(np.uint8);z=1.6 if c else 1;e=lambda s:cv2.getStructuringElement(2,(s,s));m=(q[...,0]>.05).astype(np.uint8)*255;d=cv2.dilate(m,e(int(64*z)|1));top=m.copy();ytop=np.where(m.any(1))[0][0];hx=int(np.where(m[ytop+60])[0].mean())
    if c: top[int(.34*1536):]=0;d=np.maximum(d,cv2.dilate(top,e(int(110*z)|1)))
    else: cv2.ellipse(d,(hx,ytop+40),(140,215),0,0,360,255,-1)
    if k in UP and not c: d[820:]=np.where(cv2.dilate(m,e(41))[820:]>0,255,0);cv2.rectangle(d,(290,640),(575,755),255,-1)
    if k in JK: d[yh+70:]=np.where(cv2.dilate(m,e(61))[yh+70:]>0,255,0)
    if k=='s17': w_=np.zeros_like(m);w_[560:1200,:520]=m[560:1200,:520];d=np.maximum(d,cv2.dilate(w_,e(201)));d[:300]=np.where(d[:300]>0,d[:300],0)
    if k in('s15','s16'): d=np.maximum(d,cv2.dilate(m,e(121)));xs=np.where(m[1150:].any(0))[0];d[1230:1530,max(0,xs[0]-95):xs[-1]+95]=255
    cv2.imwrite(P+f'refB_{k}_i.png',i);cv2.imwrite(P+f'refB_{k}_m.png',d);cv2.imwrite(P+f'refB_{k}_b.png',b);J.append(dict(id=k,init=P+f'refB_{k}_i.png',mask=P+f'refB_{k}_m.png',base=P+f'refB_{k}_b.png',prompt=A+t+T,seeds=[995000+n*20+OFF+j for j in range(1,NS+1)],denoise=.78 if c else .745,lora=.8,out=P+'refsB'))
json.dump(J,open(P+'refsB.json','w'),ensure_ascii=False,indent=1);R=[]
for j in J:
    i=cv2.resize(cv2.imread(j['init']),(300,533),interpolation=3);m=cv2.resize(cv2.imread(j['mask'],0),(300,533));i[...,1]=np.where(m>0,i[...,1],(i[...,1]*.6).astype(np.uint8));cv2.putText(i,j['id'],(5,22),0,.7,(0,0,255),2);R.append(i)
R+=[R[0]*0]*(-len(R)%7);cv2.imwrite(P+'review/ib.jpg',np.vstack([np.hstack(R[i:i+7]) for i in range(0,len(R),7)]));print('REFSB',len(J))
