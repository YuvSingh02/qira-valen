"""w_shots.py SHOT[,SHOT] [ref|look|drive] : movements of the Reel on v.blend, one locked camera. ref = picture for the start photo, look = contact sheet frames, drive = driver frames"""
import sys,math,json,os;IDS=sys.argv[1].split(',');JOB=sys.argv[2];sys.argv=['x','x','x']
import bpy,numpy as np
from mathutils import Matrix,Quaternion,Vector
exec(open('w_anim.py').read().split("LOG=[]")[0].replace("filepath='w.blend'","filepath='v.blend'"));exec(open('shotsB.py').read());ob=bpy.data.objects
def B(d): return un(np.array(d,float))
# hand poses: bone it moves with, wrist (x outward), fingers, back of the hand, elbow
H={'side':('root',(.235,-.045,.835),(0,-.22,-1),(1,-.25,0),(.45,1,0)),'hip':('root',(.200,-.010,1.015),(-.40,-.62,-.62),(1,-.25,.1),(1,.55,-.05)),
'hugL':('spine01',(-.075,-.175,1.225),(-1,.22,.18),(.1,-1,.15),(.7,-.5,-1)),'hugR':('spine01',(-.055,-.215,1.165),(-1,.22,.22),(.1,-1,.15),(.7,-.5,-1)),
'cross':('spine01',(-.06,-.20,1.13),(-1,.2,.05),(.1,-1,.15),(.8,-.4,-.9)),
'waist':('root',(.150,-.135,1.035),(-.45,-.35,-.8),(.55,-.8,.2),(1,.6,0)),'hold':('spine01',(.165,-.300,1.235),(-.25,-.75,.35),(.45,-.25,.9),(.8,.2,-1)),
'boots':('spine01',(.245,-.235,1.265),(-.35,-.55,.75),(.9,.1,.1),(.7,.2,-1)),'low':('spine01',(.165,-.285,1.10),(-.25,-.85,.1),(.45,-.25,.9),(.8,.2,-1)),
'collar':('spine01',(.105,-.150,1.285),(-.25,.15,.95),(.45,-.9,0),(.9,.1,-.9)),'neck':('neck01',(.098,-.150,1.318),(-.30,.12,.95),(.4,-.9,0),(.9,.1,-.9)),'necklow':('neck01',(.098,-.150,1.285),(-.30,.12,.95),(.4,-.9,0),(.9,.1,-.9)),
'ears':('head',(.165,-.045,1.455),(-.15,.05,1),(1,-.1,.1),(.55,-.25,-1)),'cups':('spine01',(.130,-.275,1.075),(-.25,-.25,.95),(1,.05,.1),(.9,.1,-1)),
'wide':('spine01',(.375,-.230,1.215),(.95,-.25,.15),(0,.25,-1),(.1,.6,-1)),'high':('spine01',(.300,-.130,1.600),(.75,-.1,.65),(0,1,-.5),(.4,.5,-1)),
'show':('spine01',(.265,-.265,1.190),(-.55,-.2,.8),(.75,.6,.1),(.8,.2,-1)),'palm':('spine01',(.035,-.270,1.270),(-.45,-.85,.12),(0,-.1,-1),(.8,.1,-1)),'temple':('head',(.150,-.120,1.440),(-.35,.10,.93),(.9,.35,-.1),(.9,0,-1))}
WEAR={'lounge':['Top_ivory','Shorts','Socks','Legs_skin'],'trousers':['Top_ivory','Snow_trousers','Socks'],'boots':['Top_ivory','Snow_trousers','BOOTS'],'knit':['Knit_body','Knit_neck','Snow_trousers','BOOTS'],
'jacket':['JACKET','Snow_trousers','BOOTS'],'muffs':['JACKET','Snow_trousers','BOOTS','MUFFS'],'all':['JACKET','Snow_trousers','BOOTS','MUFFS','GLASSES']}
SET={'BOOTS':['Snow_boots','Toecap.L','Toecap.R','Sole.L','Sole.R'],'JACKET':['Puffer_red','Puffer_collar','Knit_neck'],'MUFFS':['Earmuff.L','Earmuff.R','Earmuff_band'],'GLASSES':[o.name for o in ob if o.name.startswith('W_Sung')]}
ALL=['Top_ivory','Shorts','Socks','Snow_trousers','Knit_body','Legs_skin']+sum(SET.values(),[]);cam=ob['Camera_full'];cam.location=(.0107,-3.004,.98);cam.rotation_euler=(1.52367,0,0);cam.data.lens=50
face=[o for o in ob if o.type=='MESH' and o.data.shape_keys];gz=ob['CTRL_gaze'];pbod=ob['Body_skin'].modifiers['show']
def shape(nm,v):
    for o in face:
        k=o.data.shape_keys.key_blocks.get(nm)
        if k: k.value=v
NUM=dict(w=0,yaw=0,lean=0,ty=0,tr=0,hy=0,hp=0,hr=0,dip=0,up=0,shrug=0,hz=0,hx=0,hyy=0,smile=.35,smirk=0,blink=0,gx=0,gz=1.12,shiver=0,px=0,pz=0,prot=0,swing=0);FT=dict(fL=(0,0,0,0,0),fR=(0,0,0,0,0))
def track(S):
    st=dict(NUM);st.update(FT);st.update(L='side',R='side');K=[]
    for f,c in S['keys']: st=dict(st);st.update(c);K.append((f,st))
    def at(f):
        if f<=K[0][0]: return K[0][1],K[0][1],0.
        for (a,x),(b,y) in zip(K,K[1:]):
            if f<=b: return x,y,sm((f-a)/(b-a))
        return K[-1][1],K[-1][1],0.
    return at
rp=Matrix;rng=np.random.default_rng(5)
def frame(S,at,f,first):
    x,y,e=at(f);LV=dict(w=(.13,41,.3),hr=(1.5,47,1.1),ty=(1.3,53,.2),hy=(1.4,59,2.),shrug=(.7,37,.6)) if JOB!='ref' else {};n=lambda k,l=0:(lambda q:q[0][k]*(1-q[2])+q[1][k]*q[2])(at(f-l))+(LV[k][0]*math.sin(2*math.pi*(f-l)/LV[k][1]+LV[k][2]) if k in LV else 0);CY=-.30 if S['close'] else 0;dz=0 if 'BOOTS' in WEAR[S['wear']] else -.022
    br=math.sin(2*math.pi*f/92);w=n('w');sh=n('shiver')*(math.sin(f*1.55)+.5*math.sin(f*2.3));D={};yaw=n('yaw');wl=n('w',3)
    D['root']=rz(dg(yaw+4*w))@ry(dg(-8*w))@rx(dg(.35*n('lean')));tq=rz(dg(yaw+n('ty',2)-3*wl+.5*sh))@ry(dg(3.6*wl+n('tr',2)))@rx(dg(n('lean',1)-.8+.7*br))
    mid=lambda t:Matrix(D['root'].tolist()).to_quaternion().slerp(Matrix(tq.tolist()).to_quaternion(),t).to_matrix();
    for k,t in (('spine05',.2),('spine04',.4),('spine03',.6),('spine02',.85)): D[k]=np.array(mid(t))
    D['spine01']=tq;hq=rz(dg(n('hy',3)-2*wl+.8*sh))@ry(dg(-n('hr',3)-3.5*n('w',6)))@rx(dg(n('hp',3)+1.5));D['neck01']=np.array(Matrix(tq.tolist()).to_quaternion().slerp(Matrix(hq.tolist()).to_quaternion(),.45).to_matrix());D['head']=hq
    for s,sg in (('L',1),('R',-1)): D['clavicle.'+s]=D['spine01']@ry(dg(-sg*(2+.6*br+n('shrug',1)+.8*abs(sh))))
    root=np.array([.074*w+n('px')*0,.010-.006*abs(w)+CY+.0016*n('lean'),-.022-.006*(1-abs(w))+dz-n('dip')+n('up')]);ank={};Rf={};pole={}
    for s,sg in (('L',1),('R',-1)):
        a=np.array(x['f'+s],float)*(1-e)+np.array(y['f'+s],float)*e;lift=dg(a[3]);Y=rz(dg(sg*9+a[4]));tv=H0['toe1-1.'+s]-H0['foot.'+s];fp=np.array([sg*S.get('st',.125)+a[0],-.030+CY+a[1],H0['foot.'+s][2]+dz+a[2]]);tp=fp+Y@tv;ank[s]=tp-Y@rx(lift)@tv;Rf[s]=Y@rx(lift)
        for j in range(1,6): D[f'toe{j}-1.{s}']=Y if a[2]<.01 else Rf[s]
        pole[s]=un(rz(dg(sg*8+a[4]*.7+yaw*.4))@np.array([0,-1.,0]))
    for _ in range(14):
        G,X=fk(D,root);ex=max(np.linalg.norm(ank[s]-X['upperleg01.'+s])-.993*sum(LEG[s]) for s in 'LR')
        if ex<=0: break
        root[2]-=ex*1.02
    legs(D,root,ank,Rf,pole);G,X=fk(D,root);wr={};ep={};RW={}
    for s,sg in (('L',1),('R',-1)):
        def one(q):
            nm=q[s];b,p,fd,bk,po=H.get(nm+s) or H[nm];M=lambda v:np.array([sg*v[0],v[1],v[2]],float);P_=X[b]+G[b]@(M(p)-H0[b])
            if b!='root': P_=P_+G['spine01']@np.array([n('hx'),n('hyy'),n('hz')])
            r=H0['finger3-1.'+s]-H0['wrist.'+s];palm0=np.cross(H0['finger2-1.'+s]-H0['wrist.'+s],H0['finger5-1.'+s]-H0['wrist.'+s])*sg;return P_,Matrix((frame_basis(un(G[b]@M(fd)),un(G[b]@M(bk)))@frame_basis(r,palm0).T).tolist()).to_quaternion(),un(G['spine01']@M(po))
        a,b=one(x),one(y);wr[s]=a[0]*(1-e)+b[0]*e;ep[s]=un(a[2]*(1-e)+b[2]*e);RW[s]=np.array(a[1].slerp(b[1],e).to_matrix())
        if x[s]!=y[s] and x[s] not in('neck','necklow','cups','hold','low'): wr[s]=wr[s]+G['spine01']@np.array([sg*.04,-.07,0])*math.sin(math.pi*e)
    arms(D,root,wr,RW,ep);G,X=setpose(f+1,D,root)
    bl=n('blink');[shape('blink.'+s,min(1,.05+bl)) for s in 'LR'];shape('smile',n('smile'));gz.location=(n('gx'),-3.0,n('gz'))
    for nm in S.get('props',[]):
        e_=ob['P_'+nm];g={s:X['wrist.'+s]+G['wrist.'+s]@(H0['finger3-1.'+s]-H0['wrist.'+s])*1.15 for s in 'LR'};R_=tq@rz(dg(n('prot')))@rx(dg(n('swing')))
        if nm.startswith('boot'): q_=1 if nm[-1]=='L' else -1;c=g[nm[-1]]+tq@np.array([-q_*.055,-.02,.085]);R_=tq@ry(dg(n('swing')*.6))@rz(dg(q_*-72+n('prot')*.5))
        elif nm=='glasses': c=g['R']+tq@np.array([.055,-.02,.045]);R_=tq@rz(dg(-14+n('prot')))@ry(dg(6))
        elif nm=='muffs': c=(g['L']+g['R'])/2+tq@np.array([0,-.01,-.02])
        else: c=(g['L']+g['R'])/2+tq@np.array([0,.030,-.035])
        e_.rotation_mode='QUATERNION';e_.matrix_world=Matrix.Translation(Vector(c.tolist()))@Matrix(R_.tolist()).to_4x4()@Matrix.Scale(.64 if nm.startswith('boot') else 1.,4)
    return {s:(ank[s],wr[s]) for s in 'LR'}
r=sc.render;r.use_motion_blur=False;r.image_settings.file_format='PNG';p=bpy.context.preferences.addons['cycles'].preferences
try: p.compute_device_type='OPTIX';p.get_devices();[setattr(d,'use',d.type!='CPU') for d in p.devices];sc.cycles.device='GPU'
except TypeError: sc.cycles.device='CPU'
sc.cycles.use_denoising=True;r.use_persistent_data=True
for s in 'LR':
    for n_,q in FING[s].items(): pb[n_].rotation_mode='QUATERNION'
kn=[n for n in dir(bpy) if 0]
for ID in IDS:
    S=dict(close=0,st=.125);S.update(SHOTS[ID]);vis=set(sum([SET.get(n,[n]) for n in WEAR[S['wear']]],[]));prev.clear();rig.animation_data and rig.animation_data_clear();gz.animation_data_clear()
    if JOB=='ref' and S.get('up'): vis-=set(SET['BOOTS']+['Snow_trousers'])
    if JOB=='ref' and S.get('rk'): S=dict(S,keys=[(0,dict(S['rk']))])
    for n in ALL: ob[n].hide_render=n not in vis
    for o in ob:
        if o.name.startswith('P_'): o.hide_render=not any(o.name.startswith('P_'+q) for q in S.get('props',[]))
    pbod.vertex_group='showl' if S['wear'] in('lounge','trousers','boots') else 'show'
    for s in 'LR':
        cu=S.get('fing',1.);[setattr(pb[n_],'rotation_quaternion',Quaternion((1,0,0,0)).slerp(q,cu)) for n_,q in FING[s].items()]
    cam.data.lens=90 if S['close'] else 50;cam.data.shift_y=.4 if S['close'] else 0;at=track(S);L=S['len']
    for n in ('Floor','Backdrop'): ob[n].hide_render=JOB=='ref'
    ob['Floor'].location.z=-.028;r.film_transparent=JOB=='ref';r.image_settings.color_mode='RGBA' if JOB=='ref' else 'RGB'
    fs={'ref':[S.get('ref',0)],'look':list(range(0,L,max(1,L//6))),'drive':range(L)}[JOB];r.resolution_x,r.resolution_y={'ref':(864,1536),'look':(216,384),'drive':(576,1024)}[JOB];sc.cycles.samples={'ref':32,'look':6,'drive':12}[JOB]
    for f in fs:
        frame(S,at,f,f==fs[0]);rig.animation_data and rig.animation_data_clear();bpy.context.view_layer.update();r.filepath=f'/workspace/sg/reelB/{JOB}/{ID}'+('.png' if JOB=='ref' else f'/{f+1:04d}.png')
        if os.environ.get('LOCAL'): r.filepath=r.filepath.replace('/workspace/sg','/tmp')
        bpy.ops.render.render(write_still=True)
    print('SHOT_OK',ID,len(fs),flush=True)
