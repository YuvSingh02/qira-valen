"""w_anim.py sway|turn OUT.blend : full-body movement on w.blend, 30 fps. turn = recorded human turn on the spot (CMU 69_17, free use), pauses tightened, one full turn. sway = weight shift with both feet planted. Prints foot contact."""
import bpy,sys,math,pickle,numpy as np,bvh
from mathutils import Matrix,Quaternion,Vector
MODE,OUT=sys.argv[-2:];bpy.ops.wm.open_mainfile(filepath='w.blend');sc=bpy.context.scene;rig=bpy.data.objects['QiraRef_Rig'];pb=rig.pose.bones;DB=rig.data.bones
R0={b.name:np.array(b.matrix_local.to_3x3()) for b in DB};H0={b.name:np.array(b.head_local) for b in DB};par={b.name:(b.parent.name if b.parent else None) for b in DB}
order=[];
def walk(b): order.append(b.name);[walk(c) for c in b.children]
[walk(b) for b in DB if not b.parent]
un=lambda v:v/np.linalg.norm(v);sm=lambda t:t*t*(3-2*t)
def arc(a,b):  # shortest rotation a -> b
    a,b=un(a),un(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def rx(a): c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
dg=math.radians
def frame_basis(d,pole):  # orthonormal frame: x = direction, y = towards pole
    x=un(d);y=un(pole-x*(pole@x));return np.stack([x,y,np.cross(x,y)],1)
def limb(h,t,l1,l2,pole):  # two-bone: root, target, lengths, bend direction -> middle joint
    d=t-h;L=min(np.linalg.norm(d),(l1+l2)*.9995);x=un(d);a=(l1*l1-l2*l2+L*L)/(2*L);r=math.sqrt(max(l1*l1-a*a,0));y=un(pole-x*(pole@x));return h+x*a+y*r,h+x*L
def fk(D,root):  # D world turn from rest per bone (missing = parent's); -> world turns, head positions
    G={};X={}
    for n in order:
        p=par[n];G[n]=D.get(n,G[p] if p else np.eye(3));X[n]=(X[p]+G[p]@(H0[n]-H0[p])) if p else H0[n]+root
    return G,X
D_=pickle.load(open('pose.pkl','rb'));ident=Quaternion((1,0,0,0));FING={s:{n:Quaternion(q).slerp(ident,.62) for n,q in D_['POSE'][s]['grip'][1].items()} for s in 'LR'}
prev={}
def setpose(f,D,root):
    G,X=fk(D,root)
    for n in order:
        b=pb[n]
        if n.startswith(('finger','eye','lowerarm0')): continue
        p=par[n];M=R0[n].T@(G[p].T if p else np.eye(3))@G[n]@R0[n];q=Matrix(M.tolist()).to_quaternion()
        if n in prev and prev[n].dot(q)<0: q.negate()
        prev[n]=q;b.rotation_mode='QUATERNION';b.rotation_quaternion=q
        if n in D or f==1: b.keyframe_insert('rotation_quaternion',frame=f)
    r=pb['root'];r.location=Vector((R0['root'].T@root).tolist());r.keyframe_insert('location',frame=f);return G,X
AK={s:'foot.'+s for s in 'LR'};LEG={s:(np.linalg.norm(H0['lowerleg01.'+s]-H0['upperleg01.'+s]),np.linalg.norm(H0['foot.'+s]-H0['lowerleg01.'+s])) for s in 'LR'}
def legs(D,root,ank,Rf,pole):
    """thigh and shin so that the ankle meets its target exactly"""
    G,X=fk(D,root)
    for s in 'LR':
        h=X['upperleg01.'+s];k,a=limb(h,ank[s],*LEG[s],pole[s]);r1=H0['lowerleg01.'+s]-H0['upperleg01.'+s];r2=H0['foot.'+s]-H0['lowerleg01.'+s];p0=np.array([0,-1.,0])
        D['upperleg01.'+s]=frame_basis(k-h,pole[s])@frame_basis(r1,p0).T;D['lowerleg01.'+s]=frame_basis(a-k,pole[s])@frame_basis(r2,p0).T;D['foot.'+s]=Rf[s]
    return D
def arms(D,root,wr,Rw,pole):
    G,X=fk(D,root)
    for s in 'LR':
        a='IK_upper.'+s;b='IK_lower.'+s;w='wrist.'+s;h=X[a];l1=np.linalg.norm(H0[b]-H0[a]);l2=np.linalg.norm(H0[w]-H0[b]);e,t=limb(h,wr[s],l1,l2,pole[s]);r1=H0[b]-H0[a];r2=H0[w]-H0[b];n0=un(np.cross(r1,r2));q0=np.cross(n0,un(r1))
        # rest bend direction of this rig: elbow slightly back
        pr=np.array([0,1.,0]);D[a]=frame_basis(e-h,pole[s])@frame_basis(r1,pr).T;D[b]=frame_basis(t-e,pole[s])@frame_basis(r2,pr).T;D[w]=Rw[s] if Rw else D[b]
    return D
LOG=[]
if MODE=='sway':
    N=81;foot={'L':np.array([.105,-.030,H0['foot.L'][2]]),'R':np.array([-.105,-.030,H0['foot.R'][2]])};toe={s:foot[s]+np.array([(1 if s=='L' else -1)*.030,-.12,0]) for s in 'LR'}
    # weight: +1 on her left leg (picture right), -1 on her right; slow in the ends, like a real shift
    K=[(1,-.55),(16,-.62),(36,1.0),(43,.96),(64,-1.0),(73,-.94),(81,-.9)]
    def w_(f):
        for (a,x),(b,y) in zip(K,K[1:]):
            if a<=f<=b: return x+(y-x)*sm((f-a)/(b-a))
        return K[-1][1]
    for f in range(1,N+1):
        w=w_(f);wl=w_(max(1,f-4));wh=w_(max(1,f-7));br=math.sin(2*math.pi*f/95);root=np.array([.074*w,.010-.006*abs(w),-.022-.006*(1-abs(w))]);D={}
        D['root']=rz(dg(4*w))@ry(dg(-8.5*w));P=D['root'];D['spine05']=rz(dg(2.5*w))@ry(dg(-2.5*w));D['spine04']=rz(dg(1*w))@ry(dg(1.5*w));D['spine03']=rz(dg(-1.5*wl))@ry(dg(4.0*wl));D['spine02']=rz(dg(-3*wl))@ry(dg(4.5*wl))@rx(dg(-.8*br));D['spine01']=rz(dg(-3.5*wl))@ry(dg(3.8*wl))@rx(dg(-1.0+.6*br));D['neck01']=rz(dg(-2*wh))@ry(dg(.5*wh));D['head']=rz(dg(-3*wh))@ry(dg(-5.0*wh))@rx(dg(1.5))
        for s,sg in (('L',1),('R',-1)): D['clavicle.'+s]=D['spine01']@ry(dg(-sg*(2.0+.6*br)))
        ank={};Rf={};pole={}
        for s,sg in (('L',1),('R',-1)):
            free=max(0,-w*sg);lift=dg(17*sm(min(1,free*1.05)));Y=rz(dg(sg*7));tv=H0['toe1-1.'+s]-H0['foot.'+s];tp=foot[s]+Y@tv;ank[s]=tp-Y@rx(lift)@tv;Rf[s]=Y@rx(lift)  # heel comes up, toes stay flat
            for j in range(1,6): D[f'toe{j}-1.{s}']=Y
            pole[s]=un(rz(dg(sg*9-sg*10*free))@np.array([0,-1.,0]))
        legs(D,root,ank,Rf,pole);G,X=fk(D,root);wr={};Rw={};ep={}
        for s,sg in (('L',1),('R',-1)):  # hands rest on the hips and move with the pelvis
            hp=X['root']+G['root']@(np.array([sg*.172,-.030,.985])-H0['root']);wr[s]=hp+G['root']@np.array([sg*.030,.022,.035]);ep[s]=un(np.array([sg*1.,.55,-.05]));e,_=limb(X['IK_upper.'+s],wr[s],1,1,ep[s])
        arms(D,root,wr,None,ep)
        for s,sg in (('L',1),('R',-1)):
            fdir=un(G['root']@np.array([-sg*.40,-.62,-.62]));r=H0['finger3-1.'+s]-H0['wrist.'+s];back=np.array([0,0,1.]) ;palm0=np.cross(H0['finger2-1.'+s]-H0['wrist.'+s],H0['finger5-1.'+s]-H0['wrist.'+s])*sg;palm=G['root']@np.array([sg*1.,-.25,.1]);D['wrist.'+s]=frame_basis(fdir,palm)@frame_basis(r,palm0).T
        G,X=setpose(f,D,root);LOG.append({s:(G['foot.'+s]@(H0['toe1-1.'+s]-H0['foot.'+s])+X['foot.'+s],X['foot.'+s]) for s in 'LR'})
    gz=[(1,(0,-2.72,1.12))]
else:
    n,p,o,R,X,dt,J=bvh.load(__import__('os').environ.get('BVH','/tmp/cmu/69_17.bvh'));C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float);R=np.einsum('ab,jnbc,dc->jnad',C,R,C);X=np.einsum('ab,jnb->jna',C,X);ix=n.index;O={a:C@b for a,b in zip(n,o)}
    fw=R[ix('Hips')][:,:,1]*-1;yaw=np.unwrap(np.arctan2(fw[:,0],-fw[:,1]));T=np.arange(len(yaw))*dt;k0=60  # steady after the calibration pose
    y0=np.median(yaw[k0:k0+60]);yv=yaw-y0;sgn=np.sign(yv[-1]);
    # new timing: turning speed evened out (pauses pass quickly), slow in, quick middle, slow out
    prog=np.maximum.accumulate(np.clip(sgn*yv/ (2*math.pi),0,1));a=np.argmax(prog>.012);b=np.argmax(prog>.985);N=113;base=.38*(T-T[a])/(T[b]-T[a])+.62*(prog-prog[a])/(prog[b]-prog[a]);base=np.maximum.accumulate(base);s0,s1=10,98
    def src(f):
        t=np.clip((f-s0)/(s1-s0),0,1);e=.30*t+.70*sm(t)
        if f<s0: return T[a]-(s0-f)/30
        if f>s1: return T[b]+(f-s1)/30
        return np.interp(e,base[a:b+1],T[a:b+1])
    def at(A,t):
        q=min(max(t/dt,0),len(T)-1.001);i=int(q);return A[i]*(1-(q-i))+A[i+1]*(q-i)
    def rat(j,t): U,_,V=np.linalg.svd(at(R[ix(j)],t));return U@V
    Lm=np.mean([np.linalg.norm(O[s+'Leg'])+np.linalg.norm(O[s+'Foot']) for s in ('Left','Right')]);Lt=np.mean([sum(LEG[s]) for s in 'LR']);k=Lt/Lm;Z=rz(-y0);name={'L':'Left','R':'Right'}
    fl=min(X[ix('LeftFoot')][:,2].min(),X[ix('RightFoot')][:,2].min());ts=np.array([src(f) for f in range(1,N+1)]);ref0=np.mean([at(X[ix('LeftFoot')],ts[0]),at(X[ix('RightFoot')],ts[0])],0)
    gl=lambda P_:Z@((P_-np.array([ref0[0],ref0[1],fl]))*k);A0={}
    for s in 'LR':
        a_=O[name[s]+'ForeArm'];A0[s]=(arc(H0['IK_lower.'+s]-H0['IK_upper.'+s],a_),arc(H0['wrist.'+s]-H0['IK_lower.'+s],O[name[s]+'Hand']))
    Q=[];tr={s:np.array([gl(at(X[ix(name[s]+'Foot')],t)) for t in ts]) for s in 'LR'};hip=np.array([gl(at(X[ix('Hips')],t)) for t in ts])
    from numpy import convolve
    def soft(A,m=3): w=np.hanning(2*m+3)[1:-1];w/=w.sum();return np.stack([np.convolve(np.pad(A[:,c],m,'edge'),w,'valid') for c in range(A.shape[1])],1)
    hip=soft(hip,3);FR={s:[Z@rat(name[s]+'Foot',t)@Z.T@Z for t in ts] for s in 'LR'}
    # planted feet: a foot that is low and slow stays exactly where it is
    plant={}
    for s in 'LR':
        h=tr[s][:,2];v=np.r_[0,np.linalg.norm(np.diff(tr[s][:,:2],axis=0),axis=1)];pl=(h<np.percentile(h,12)+.030)&(v<.020);i=0;runs=[]
        while i<N:
            if pl[i]:
                j=i
                while j+1<N and pl[j+1]: j+=1
                if j-i>=3: runs.append((i,j))
                i=j+1
            else: i+=1
        plant[s]=runs
    print('planted',{s:[(a+1,b+1) for a,b in r] for s,r in plant.items()})
    PH={};hz=H0['foot.L'][2];Rf_all={'L':[],'R':[]};An={'L':np.zeros((N,3)),'R':np.zeros((N,3))}
    for s,sg in (('L',1),('R',-1)):
        yawf=[];
        for i in range(N): d=FR[s][i]@np.array([0,-1.,0]);yawf.append(math.atan2(d[0],-d[1]))
        yawf=np.unwrap(np.array(yawf));off=yawf[0]-dg(-sg*0)
        hbase=np.mean([tr[s][a:b+1,2].mean() for a,b in plant[s]]);pos=tr[s].copy();pos[:,2]=np.maximum(pos[:,2]-hbase,0)*.85+hz;yy=yawf.copy()
        for a,b in plant[s]: pos[a:b+1,:2]=pos[a:b+1,:2].mean(0);pos[a:b+1,2]=hz;yy[a:b+1]=yy[a:b+1].mean()
        # a real step needs time: at least nine frames between two plants
        P_=[list(q) for q in plant[s]]
        for u,w in zip(P_,P_[1:]):
            while w[0]-u[1]<9 and (u[1]-u[0]>4 or w[1]-w[0]>4):
                if u[1]-u[0]>=w[1]-w[0]: u[1]-=1
                else: w[0]+=1
        plant[s]=[tuple(q) for q in P_];PH[s]=np.zeros(N)
        for (a,b),(c,d) in zip(plant[s],plant[s][1:]):
            m=c-b
            for i in range(b+1,c):
                t=(i-b)/m;e=sm(t);pos[i,:2]=pos[b,:2]*(1-e)+pos[c,:2]*e;pos[i,2]=hz+.055*math.sin(math.pi*t)**1.2;yy[i]=yy[b]*(1-e)+yy[c]*e;PH[s][i]=math.cos(math.pi*t)
        a=plant[s][0][0];b=plant[s][-1][1];pos[:a]=pos[a];yy[:a]=yy[a];pos[b+1:]=pos[b];yy[b+1:]=yy[b];An[s]=pos
        for i in range(N):
            lift=max(0,pos[i,2]-hz);Rf_all[s].append(rz(yy[i])@rx(PH[s][i]*min(lift*5.5,.32)))
    for f in range(1,N+1):
        i=f-1;t=ts[i];q=lambda j:Z@rat(j,t);root=np.array([hip[i,0],hip[i,1],0])-np.array([H0['root'][0],-.0,0]);root[1]-=0
        root[2]=.02;D={};rel=lambda j,g=1.:Z@rat(j,t)@rat(j,ts[0]).T@Z.T  # her own upright posture, only the change is taken over
        D['root']=rel('Hips');D['spine05']=rel('LowerBack');D['spine03']=rel('Spine');D['spine02']=rel('Spine1');D['spine01']=D['spine02'];D['neck01']=rel('Neck');D['head']=rel('Head')
        G,X_=fk(D,root)
        # pelvis over the recorded hip joints
        c=(X_['upperleg01.L']+X_['upperleg01.R'])/2;m=(gl(at(X[ix('LeftUpLeg')],t))+gl(at(X[ix('RightUpLeg')],t)))/2;root[:2]+=(m-c)[:2]
        kn={s:gl(at(X[ix(name[s]+'Leg')],t)) for s in 'LR'};hp={s:gl(at(X[ix(name[s]+'UpLeg')],t)) for s in 'LR'}
        pole={s:un(.5*(Rf_all[s][i]@np.array([0,-1.,0]))+.5*(D['root']@np.array([0,-1.,0]))) for s in 'LR'}
        # never stretch a leg: lower the pelvis if a target is too far
        for _ in range(12):
            G,X_=fk(D,root);ex=max(np.linalg.norm(An[s][i]-X_['upperleg01.'+s])-.987*sum(LEG[s]) for s in 'LR')
            if ex<=0: break
            root[2]-=ex*1.02
        Q.append((D,root,{s:An[s][i] for s in 'LR'},{s:Rf_all[s][i] for s in 'LR'},pole))
    rz_=np.array([q[1] for q in Q]);rs=soft(rz_,4);lo=np.array([rz_[max(0,i-4):i+5,2].min() for i in range(N)]);rs[:,2]=soft(lo[:,None],4)[:,0]
    for f in range(1,N+1):
        D,root,ank,Rf,pole=Q[f-1];root=rs[f-1];t=ts[f-1];legs(D,root,ank,Rf,pole)
        for s in 'LR':
            if ank[s][2]<hz+.02:
                for j in range(1,6): D[f'toe{j}-1.{s}']=Rf[s]
        for s,sg in (('L',1),('R',-1)):
            out=ry(dg(-sg*9));c=D['spine01'];U=Z@rat(name[s]+'Arm',t)@A0[s][0];L=Z@rat(name[s]+'ForeArm',t)@A0[s][1];o_=c@out@c.T;D['clavicle.'+s]=c;D['IK_upper.'+s]=o_@U;D['IK_lower.'+s]=o_@L;D['wrist.'+s]=o_@L
        G,X_=setpose(f,D,root);LOG.append({s:(G['foot.'+s]@(H0['toe1-1.'+s]-H0['foot.'+s])+X_['foot.'+s],X_['foot.'+s]) for s in 'LR'})
    yb=np.degrees(np.unwrap([math.atan2(*( (Q[i][0]['root']@np.array([0,-1,0]))[[0,1]]*np.array([1,-1]))) for i in range(N)]));print('steps',{s:[(b+1,c+1) for (a,b),(c,d) in zip(plant[s],plant[s][1:])] for s in plant},'body yaw every 8 frames',yb[::8].round().astype(int).tolist(),yb[-1].round())
    # eyes: camera while it can be seen, otherwise ahead of the head
    gz=[]
    for f in range(1,N+1,4):
        h=Q[f-1][0]['head'];d=h@np.array([0,-1.,0]);hp_=np.array([rs[f-1][0],rs[f-1][1]-.1,1.5]);c=np.array([0,-2.72,1.12]);w=sm(max(0,min(1,(un(c-hp_)@d-.45)/.35)));gz.append((f,tuple(c*w+(hp_+d*2.2)*(1-w))))
for s in 'LR':
    for n_,q in FING[s].items(): pb[n_].rotation_mode='QUATERNION';pb[n_].rotation_quaternion=q;pb[n_].keyframe_insert('rotation_quaternion',frame=1)
g=bpy.data.objects['CTRL_gaze']
for f,v in gz: g.location=v;g.keyframe_insert('location',frame=f)
face=[o for o in bpy.data.objects if o.type=='MESH' and o.data.shape_keys]
def shape(nm,keys):
    for o in face:
        k=o.data.shape_keys.key_blocks.get(nm)
        if k:
            for f,v in keys: k.value=v;k.keyframe_insert('value',frame=f)
bl={'sway':[24,58],'turn':[30,92]}[MODE]
for s in 'LR': shape('blink.'+s,sorted([(1,.05),(N,.05)]+[x for b in bl for x in ((b-3,.05),(b,1),(b+4,.05))]))
shape('smile',[(1,.32),(N//2,.40),(N,.55)])
sc.frame_start,sc.frame_end=1,N;sc.frame_set(1)
if MODE=='turn':  # camera stands so that she stays in the middle; it does not move
    c=bpy.data.objects['Camera_full'];m=(An['L']+An['R']).mean(0)/2;e=min(An['L'][:,1].min(),An['R'][:,1].min());c.location.x=float(m[0]);c.location.y=-2.93+min(0,float(e)+.03)*.6;print('camera',c.location[:],'feet range y',e,'drift',((An['L'][-1]+An['R'][-1]-An['L'][0]-An['R'][0])/2).round(3))
from bpy_extras.object_utils import world_to_camera_view as w2c
import json
cm=bpy.data.objects['Camera_full']
if MODE=='sway': cm.location.y=-2.98
cm.rotation_euler[0]=math.radians(87.3);bpy.context.view_layer.update();pr=lambda v:[round(w2c(sc,cm,Vector([float(x) for x in v])).x*576,1),round((1-w2c(sc,cm,Vector([float(x) for x in v])).y)*1024,1)]
J2=[]
for l in LOG: J2.append({s_:dict(ankle=pr(l[s_][1]),toe=pr(l[s_][0]),low=bool(l[s_][0][2]<H0['toe1-1.'+s_][2]+.004)) for s_ in 'LR'})
json.dump(dict(frames=J2,px_per_m=round(576/(1.95*9/16)*2.72/2.98,1),plants={s_:[list(q) for q in plant[s_]] for s_ in 'LR'} if MODE=='turn' else {s_:[[0,N-1]] for s_ in 'LR'}),open(OUT.replace('.blend','.json'),'w'))
# ---- contact report from the finished pose
A={s:np.array([l[s][1] for l in LOG]) for s in 'LR'};TO={s:np.array([l[s][0] for l in LOG]) for s in 'LR'}
for s in 'LR':
    tz=TO[s][:,2];v=np.r_[0,np.linalg.norm(np.diff(TO[s][:,:2],axis=0),axis=1)]*1000;low=tz<H0['toe1-1.'+s][2]+.006;print('foot',s,'toe on ground in',int(low.sum()),'of',N,'frames; slide while on ground: largest',v[low].max().round(1),'mm per frame, median',np.median(v[low]).round(2),'; lowest toe',((tz-H0['toe1-1.'+s][2])*1000).min().round(1),'mm')
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True);print('ANIM_OK',N)
