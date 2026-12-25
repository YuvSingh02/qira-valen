# Builds the identity-audit sheets from configs/v2_identity_audit.json. Run from the repo root.
import json,os,textwrap
R='/workspace/qira_v2/'
D=json.load(open('configs/v2_identity_audit.json'))['images']
full=lambda n:f'{R}dataset/accepted40_v2/QV2-{n}.png'
os.makedirs(R+'audit/sheets',exist_ok=True)
from PIL import Image,ImageDraw,ImageFont
import matplotlib
P=os.path.join(matplotlib.get_data_path(),'fonts/ttf/DejaVuSans')
f=lambda s,b=0:ImageFont.truetype(P+('-Bold' if b else '')+'.ttf',s)
BG=(24,25,28);W,H=512,640;G=14
COL={'A':(90,200,120),'B':(240,180,60),'C':(235,90,80),'R':(130,170,230)}
BY={d['id']:d for d in D}
RN=dict(master_front='V2 front master (= wavy)',hair_straight='Straight',hair_tail='High ponytail',hair_bun='Messy bun',hair_wet='Wet, slicked back',smile='Smile',left34='Left three-quarter',right34='Right three-quarter',leftprofile='Left profile',rightprofile='Right profile')
def cell(k,why):
    ref=k in RN;d=None if ref else BY[k];th=250 if why else 62
    c=Image.new('RGB',(W,H+th),(38,40,45));c.paste(Image.open(f"{R}audit/faces/{dict(master_front='ref_master_front').get(k,'ref_'+k) if ref else k}.png").convert('RGB').resize((W,H),3),(0,th if 0 else 0))
    q=ImageDraw.Draw(c);col=COL['R'] if ref else COL[d['grade']];q.rectangle((0,H,W,H+6),fill=col)
    q.text((10,H+13),('REFERENCE' if ref else f"{d['id']}   {d['grade']}"),font=f(25,1),fill=col)
    q.text((215,H+13),RN[k] if ref else f"Klein {d['model']}",font=f(20),fill=(235,235,235))
    q.text((10,H+42),'' if ref else f"{d['hair']}, {d['view']}, {d['expr']}",font=f(15),fill=(170,170,175))
    if why and not ref:
        for i,l in enumerate(textwrap.wrap(d['reason'],54)):q.text((10,H+68+i*24),l,font=f(17),fill=(230,230,230))
    return c
def sheet(name,title,rows,why=0):
    n=max(map(len,rows));th=250 if why else 62
    S=Image.new('RGB',(n*(W+G)+G,80+len(rows)*(H+th+G)),BG);q=ImageDraw.Draw(S);q.text((G,20),title,font=f(32,1),fill='white')
    for r,row in enumerate(rows):
        for i,k in enumerate(row):S.paste(cell(k,why),(G+i*(W+G),80+r*(H+th+G)))
    S.save(f'{R}audit/sheets/{name}.jpg',quality=90);print(name,S.size)
if __name__=='__main__':
    sheet('01_references','Approved V2 references, same scale',[['master_front','hair_straight','hair_tail','hair_bun','hair_wet'],['smile','left34','right34','leftprofile','rightprofile']])
    sheet('02_wavy_front','Wavy hair, front',[['master_front','001','023','054','051'],['smile','046','049','040','026']])
    sheet('03_wavy_angles','Wavy hair, angled',[['left34','020','030','056','015'],['left34','037','060'],['right34','013','rightprofile','003']])
    sheet('04_straight','Straight hair',[['hair_straight','052','044','left34','024'],['right34','005','036','039'],['leftprofile','019']])
    sheet('05_ponytail','High ponytail',[['hair_tail','035','left34','050','010'],['right34','027','leftprofile','002']])
    sheet('06_bun','Messy bun',[['hair_bun','057','016','smile','029','034'],['right34','018','rightprofile','025']])
    sheet('07_wet','Wet, slicked-back hair',[['hair_wet','008','011','053']])
    def rr(L,n=2):
        x=[y for i in L for y in (BY[i]['ref'],i)];return [x[i:i+2*n] for i in range(0,len(x),2*n)]
    faces=lambda g,l=None:[d['id'] for d in D if d['grade']==g and d['ref']!='-' and (l is None or d['lean']==l)]
    sheet('08_B_leaning_keep','B, borderline: I lean towards keeping (006, rear view, is on sheet 11)',rr(faces('B','keep')),1)
    sheet('09_B_leaning_drop','B, borderline: I lean towards dropping',rr(faces('B','drop'),3),1)
    sheet('10_C_rejected','C, rejected: exclude from training',rr(faces('C')),1)
    ims=[('Back master  REFERENCE',R+'masters/final/QIRA_V2_master_back.png','R',''),('006   B',full('006'),'B',BY['006']['reason']),('043   A   body only',full('043'),'A',BY['043']['reason'])]
    h=1200;im=[Image.open(p).convert('RGB') for _,p,_,_ in ims];im=[i.resize((round(i.width*h/i.height),h),3) for i in im]
    S=Image.new('RGB',(sum(i.width+G for i in im)+G,h+300),BG);q=ImageDraw.Draw(S);q.text((G,20),'Rear views, checked for body only',font=f(32,1),fill='white');x=G
    for i,(t,_,g,w) in zip(im,ims):
        S.paste(i,(x,80));q.text((x,h+92),t,font=f(26,1),fill=COL[g])
        for j,l in enumerate(textwrap.wrap(w,70)):q.text((x,h+132+j*28),l,font=f(20),fill=(230,230,230))
        x+=i.width+G
    S.save(R+'audit/sheets/11_rear_views.jpg',quality=90);print(S.size)
