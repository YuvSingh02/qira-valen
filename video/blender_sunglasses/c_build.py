import boot,bpy,bmesh,numpy as np,pickle,math,random
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
bpy.ops.wm.open_mainfile(filepath='/workspace/sg/b.blend')
Z=np.load('base.npz');P=Z['P'];E={k[2:]:Z[k] for k in Z.files if k[:2]=='E_'};W=pickle.load(open('w.pkl','rb'));F=pickle.load(open('f.pkl','rb'));B=pickle.load(open('b.pkl','rb'))
rig=bpy.data.objects['QiraRef_Rig'];old=bpy.data.objects['Human'];sc=bpy.context.scene
grp=lambda g:{i for i,w in W.get(g,[])}
bones=set(B);inv=[{} for _ in range(len(P))]
for g,l in W.items():
    if g in bones:
        for i,w in l: inv[i][g]=w
def mesh(name,verts,faces,smooth=True):
    m=bpy.data.meshes.new(name);m.from_pydata([tuple(v) for v in verts],[],faces);m.update()
    if smooth: m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    o=bpy.data.objects.new(name,m);sc.collection.objects.link(o);return o
def sub(name,keep,offset=None,keys=True,arm=True):
    """copy part of the human: vertices keep(set) -> object with weights and expression keys"""
    fs=[f for f in F if all(v in keep for v in f)];ids=sorted({v for f in fs for v in f});M={v:i for i,v in enumerate(ids)}
    Q=P[ids].copy()
    if offset is not None: Q=offset(ids,Q)
    o=mesh(name,Q,[[M[v] for v in f] for f in fs])
    vg={}
    for j,i in enumerate(ids):
        for g,w in inv[i].items():
            vg.setdefault(g,o.vertex_groups.get(g) or o.vertex_groups.new(name=g)).add([j],w,'REPLACE')
    if keys:
        o.shape_key_add(name='Basis')
        for k,d in E.items():
            if np.abs(d[ids]).max()>1e-5: s=o.shape_key_add(name=k,from_mix=False);s.value=0;s.data.foreach_set('co',(Q+d[ids]).ravel())
    if arm: a=o.modifiers.new('Armature','ARMATURE');a.object=rig;a.use_deform_preserve_volume=True;o.parent=rig
    return o,ids
body=grp('body');nrm=np.zeros_like(P)
for f in F:
    if f[0] in body:
        a=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]);nrm[f]+=a
nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)+1e-12
# ---- top (fitted crew neck, short sleeves) from the MakeHuman clothing layer
def ax(s):
    a=np.array(B['upperarm01.'+s][0]);c=np.array(B['lowerarm01.'+s][0]);return a,(c-a)/np.linalg.norm(c-a),np.linalg.norm(c-a)
armw=np.array([sum(w for g,w in d.items() if g.split('.')[0] in('upperarm01','upperarm02','lowerarm01','lowerarm02','wrist') or 'finger' in g or 'metacarpal' in g) for d in inv])
tg=grp('helper-tights');SL=.40
for f in F:
    if f[0] in tg: nrm[f]+=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]])
T0=sorted(tg);nrm[T0]/=np.linalg.norm(nrm[T0],axis=1,keepdims=True)+1e-12
def armt(p): s='L' if p[0]>0 else 'R';a,d,L=ax(s);return (p-a)@d/L
top={i for i in tg if P[i][2]>.80 and not(armw[i]>.5 and armt(P[i])>SL+.3)}
adj={i:set() for i in body|tg}
for f in F:
    if f[0] in adj:
        for a,c in zip(f,f[1:]+f[:1]): adj[a].add(c);adj[c].add(a)
bvs=BVHTree.FromPolygons([tuple(x) for x in P],[f for f in F if f[0] in body])
def off(ids,Q):
    M={v:i for i,v in enumerate(ids)};S=Q.copy();nb=[[M[c] for c in adj[v] if c in M] for v in ids];inr=[len(nb[i])==len(adj[v]) for i,v in enumerate(ids)]
    for it in range(6): S=np.array([.5*S[i]+.5*S[l].mean(0) if inr[i] else S[i] for i,l in enumerate(nb)])
    for i in range(len(S)):
        h=bvs.find_nearest(Vector(S[i]));d=(Vector(S[i])-h[0]).dot(h[1])
        if d<.0032: S[i]=np.array(h[0]+h[1]*.0032)
    return S
shirt,_=sub('Top_ivory_tee',top,off,keys=False)
npt=np.array([0,-.02,1.338]);nd2=np.array([0,-.30,.95]);nd2/=np.linalg.norm(nd2)
def gn(p):                                                             # <0 = cut away for the neck opening
    h=(np.array(p)-npt)@nd2;return (p[0]/.080)**2+(min(h,0)/.036)**2-1 if p[2]>1.2 else 1
def gs(p): return (SL-armt(np.array(p)))*4 if abs(p[0])>.17 else 1
bm=bmesh.new();bm.from_mesh(shirt.data);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True,smooth=.6)
for g in (gn,gs):
    val={v:g(v.co) for v in bm.verts};new=[]
    for e in list(bm.edges):
        a,c=e.verts;x,y=val[a],val[c]
        if x*y<0: t=x/(x-y);_,v=bmesh.utils.edge_split(e,a,t);val[v]=0.;new.append(v)
    bmesh.ops.connect_verts(bm,verts=new)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if sum(val[v] for v in f.verts)<0],context='FACES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bd=[e for e in bm.edges if len(e.link_faces)==1 and e.verts[0].co.z>1.05];bm.to_mesh(shirt.data);bm.free()
m=shirt.modifiers.new('thick','SOLIDIFY');m.thickness=.0018;m.offset=1
m=shirt.modifiers.new('sub','SUBSURF');m.levels=0;m.render_levels=1
# ---- body: hide what the top covers (keep a margin)
inner={i for i in body if P[i][2]<1.29 and P[i][2]>.80 and (P[i]-npt)@nd2<-.075 and not(armw[i]>.03 and armt(P[i])>-.05) and P[i][2]<1.29}
skinv={i for i in body if P[i][2]>.72 and i not in inner}
bod,bid=sub('Body_skin',skinv)
m=bod.modifiers.new('sub','SUBSURF');m.levels=1;m.render_levels=2
def attr(o,name,val): a=o.data.attributes.new(name,'FLOAT','POINT');a.data.foreach_set('value',np.asarray(val,dtype=np.float32))
q=P[bid];lips=grp('lips');lv=np.array([1. if i in lips else 0. for i in bid]);attr(bod,'lips',lv)
nails=grp('fingernails');attr(bod,'nails',[1. if i in nails else 0. for i in bid])
eL=np.array(B['eye.L'][0]);ch=np.zeros(len(bid))
for s in (1,-1): ch+=np.exp(-(((q-np.array([s*.041,-.128,eL[2]-.040]))/np.array([.017,.03,.014]))**2).sum(1))
ch+=.8*np.exp(-(((q-np.array([0,-.165,eL[2]-.035]))/np.array([.010,.02,.012]))**2).sum(1));attr(bod,'blush',ch.clip(0,1))
sock=np.zeros(len(bid))
for s in (1,-1): sock+=np.exp(-(((q-np.array([s*eL[0],-.13,eL[2]+.004]))/np.array([.018,.04,.010]))**2).sum(1))
attr(bod,'lid',sock.clip(0,1))
face=(q[:,2]>1.42)&(q[:,1]<-.05);attr(bod,'face',face.astype(float))
rp=bod.data.attributes.new('rest','FLOAT_VECTOR','POINT');rp.data.foreach_set('vector',q.astype(np.float32).ravel())
# ---- materials
def mat(name): 
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;return m,n,n.nodes['Principled BSDF']
def N(n,t,**k):
    x=n.nodes.new(t)
    for a,v in k.items(): setattr(x,a,v)
    return x
def mixc(n,f,a,c,mode='MIX'):
    x=N(n,'ShaderNodeMix',data_type='RGBA',blend_type=mode);L=n.links
    for s,v in ((x.inputs[0],f),(x.inputs[6],a),(x.inputs[7],c)):
        if hasattr(v,'links'): L.new(v,s)
        else: s.default_value=v
    return x.outputs[2]
def at(n,name): x=N(n,'ShaderNodeAttribute',attribute_name=name);return x
def mth(n,op,a,c=0.):
    x=N(n,'ShaderNodeMath',operation=op)
    for s,v in zip(x.inputs,(a,c)):
        if hasattr(v,'links'): n.links.new(v,s)
        else: s.default_value=v
    return x.outputs[0]
m,n,p=mat('Skin');L=n.links;rest=at(n,'rest').outputs['Vector']
def noise(s,det=4): x=N(n,'ShaderNodeTexNoise');x.inputs['Scale'].default_value=s;x.inputs['Detail'].default_value=det;L.new(rest,x.inputs['Vector']);return x.outputs[0]
c=mixc(n,mth(n,'MULTIPLY',noise(28),.55),(.56,.325,.215,1),(.61,.345,.235,1))
c=mixc(n,mth(n,'MULTIPLY',at(n,'blush').outputs['Fac'],.38),c,(.60,.22,.17,1))
c=mixc(n,mth(n,'MULTIPLY',at(n,'lid').outputs['Fac'],.30),c,(.36,.17,.12,1))
v=N(n,'ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=420;L.new(rest,v.inputs['Vector'])
fr=mth(n,'MULTIPLY',mth(n,'LESS_THAN',v.outputs['Distance'],.25),mth(n,'GREATER_THAN',noise(150,1),.48));fr=mth(n,'MULTIPLY',fr,at(n,'face').outputs['Fac'])
c=mixc(n,mth(n,'MULTIPLY',fr,.34),c,(.27,.115,.06,1))
c=mixc(n,mth(n,'MULTIPLY',at(n,'lips').outputs['Fac'],.72),c,(.47,.155,.14,1));c=mixc(n,mth(n,'MULTIPLY',at(n,'nails').outputs['Fac'],.8),c,(.66,.40,.34,1))
L.new(c,p.inputs['Base Color']);p.inputs['Subsurface Weight'].default_value=.14;p.inputs['Subsurface Radius'].default_value=(1,.35,.2);p.inputs['Subsurface Scale'].default_value=.007
ro=mth(n,'ADD',mth(n,'MULTIPLY',noise(90),.16),.40);ro=mth(n,'SUBTRACT',ro,mth(n,'MULTIPLY',at(n,'lips').outputs['Fac'],.12));ro=mth(n,'SUBTRACT',ro,mth(n,'MULTIPLY',at(n,'nails').outputs['Fac'],.28));L.new(ro,p.inputs['Roughness'])
bp=N(n,'ShaderNodeBump');bp.inputs['Strength'].default_value=.10;bp.inputs['Distance'].default_value=.0006;L.new(noise(900,3),bp.inputs['Height']);L.new(bp.outputs[0],p.inputs['Normal']);bod.data.materials.append(m)
m,n,p=mat('Ivory_ribbed_knit');L=n.links;p.inputs['Base Color'].default_value=(.74,.69,.60,1);p.inputs['Roughness'].default_value=.85;p.inputs['Sheen Weight'].default_value=.25
rr=shirt.data.attributes.new('rest','FLOAT_VECTOR','POINT');tmp=np.empty(len(shirt.data.vertices)*3,np.float32);shirt.data.vertices.foreach_get('co',tmp);rr.data.foreach_set('vector',tmp)
wv=N(n,'ShaderNodeTexWave',bands_direction='X');wv.inputs['Scale'].default_value=95;L.new(at(n,'rest').outputs['Vector'],wv.inputs['Vector']);bp=N(n,'ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.0008;L.new(wv.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],p.inputs['Normal']);shirt.data.materials.append(m)
# ---- eyes
hm,n,p=mat('Eye');L=n.links;tc=N(n,'ShaderNodeTexCoord');sx=N(n,'ShaderNodeSeparateXYZ');L.new(tc.outputs['Object'],sx.inputs[0])
rad=mth(n,'SQRT',mth(n,'ADD',mth(n,'MULTIPLY',sx.outputs[0],sx.outputs[0]),mth(n,'MULTIPLY',sx.outputs[2],sx.outputs[2])));front=mth(n,'LESS_THAN',sx.outputs[1],0.)
ang=mth(n,'ARCTAN2',sx.outputs[0],sx.outputs[2]);cv=N(n,'ShaderNodeCombineXYZ');L.new(mth(n,'MULTIPLY',ang,6.),cv.inputs[0]);L.new(mth(n,'MULTIPLY',rad,2.),cv.inputs[1]);nz=N(n,'ShaderNodeTexNoise');nz.inputs['Scale'].default_value=3;nz.inputs['Detail'].default_value=3;L.new(cv.outputs[0],nz.inputs[0])
ir=mixc(n,nz.outputs[0],(.045,.042,.017,1),(.155,.135,.058,1))
def step(a,b0,b1): x=N(n,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');L.new(a,x.inputs[0]);x.inputs[1].default_value=b0;x.inputs[2].default_value=b1;return x.outputs[0]
ir=mixc(n,step(rad,.24,.17),ir,(.20,.115,.03,1));ir=mixc(n,step(rad,.40,.49),ir,(.018,.02,.016,1));ir=mixc(n,step(rad,.215,.19),ir,(.002,.002,.002,1))
c=mixc(n,mth(n,'MULTIPLY',step(rad,.52,.47),front),(.70,.655,.62,1),ir);L.new(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.25;p.inputs['Coat Weight'].default_value=1;p.inputs['Coat Roughness'].default_value=.02
for s in 'LR':
    ids=sorted(grp('helper-%s-eye'%s.lower()));c0=(P[ids].max(0)+P[ids].min(0))/2;R=(P[ids].max(0)-P[ids].min(0)).mean()/2
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=32,radius=1);bmesh.ops.rotate(bm,matrix=Matrix.Rotation(math.pi/2,3,'X'),verts=bm.verts)
    for v in bm.verts:                                                   # cornea bulge
        a=math.hypot(v.co.x,v.co.z)
        if v.co.y<0 and a<.52: v.co.y-=.075*(1-(a/.52)**2)
    me=bpy.data.meshes.new('Eye.'+s);bm.to_mesh(me);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new('Eye.'+s,me);sc.collection.objects.link(o);me.materials.append(hm)
    o.matrix_world=Matrix.Translation(c0)@Matrix.Scale(R*.985,4);mw=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone='eye.'+s
    pb=rig.data.bones['eye.'+s];o.matrix_parent_inverse=(rig.matrix_world@pb.matrix_local@Matrix.Translation((0,pb.length,0))).inverted();o.matrix_basis=mw
    print('eye',s,c0.round(4),round(R,4),B['eye.'+s][0])
# ---- strands as light tubes bound to the head (lashes and brows follow the face shapes)
kd=KDTree(len(bid))
for j,i in enumerate(bid): kd.insert(P[i],j)
kd.balance();bvb=BVHTree.FromPolygons([tuple(x) for x in P],[f for f in F if f[0] in body and P[f[0]][2]>1.3])
def tubes(name,S,w0,w1,material,follow=False,sides=3):
    V=[];Fc=[]
    for s in S:
        s=np.asarray(s);k=len(s);o=len(V);T=np.gradient(s,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;U=np.cross(T,[.3,.5,.8]);U/=np.linalg.norm(U,axis=1,keepdims=True)+1e-9;Y=np.cross(T,U)
        for j in range(k):
            wd=w0+(w1-w0)*j/(k-1)
            for a in range(sides): th=2*math.pi*a/sides;V.append(s[j]+wd*(math.cos(th)*U[j]+math.sin(th)*Y[j]))
        for j in range(k-1):
            for a in range(sides): c=(a+1)%sides;Fc.append((o+j*sides+a,o+j*sides+c,o+(j+1)*sides+c,o+(j+1)*sides+a))
    V=np.array(V);o=mesh(name,V,Fc);o.data.materials.append(material);g=o.vertex_groups.new(name='head');g.add(list(range(len(V))),1,'REPLACE')
    a=o.modifiers.new('Armature','ARMATURE');a.object=rig;o.parent=rig
    if follow:
        o.shape_key_add(name='Basis');near=np.array([bid[kd.find(v)[1]] for v in np.repeat(np.array([s[0] for s in S]),[len(s)*sides for s in S],axis=0)])
        for k,d in E.items():
            if np.abs(d[near]).max()>1e-4: x=o.shape_key_add(name=k,from_mix=False);x.value=0;x.data.foreach_set('co',(V+d[near]).ravel())
    return o
hb,n,p=mat('Hair_dark_brown');p.inputs['Base Color'].default_value=(.022,.0125,.008,1);p.inputs['Roughness'].default_value=.38;p.inputs['Specular IOR Level'].default_value=.6;p.inputs['Anisotropic'].default_value=.5
lm,n,p=mat('Lash');p.inputs['Base Color'].default_value=(.008,.006,.005,1);p.inputs['Roughness'].default_value=.5
rng=np.random.default_rng(7)
# lashes: from the helper strips, inner row -> outer row
S=[]
for s in 'lr':
    for lv,(cnt,ln) in {'1':(95,1.),'2':(60,.6)}.items():
        ids=sorted(grp(f'helper-{s}-eyelashes-{lv}'));c0=(P[sorted(grp(f'helper-{s}-eye'))]).mean(0);d=np.linalg.norm(P[ids]-c0,axis=1);A=P[ids]
        o=A[np.argsort(A[:,0])];nin=A[d<np.quantile(d,.34)];nout=A[d>np.quantile(d,.7)];nin=nin[np.argsort(nin[:,0])];nout=nout[np.argsort(nout[:,0])]
        for u in np.linspace(.02,.98,cnt):
            u=np.clip(u+rng.normal(0,.004),0,1);f=lambda X:np.array([np.interp(u,np.linspace(0,1,len(X)),X[:,k]) for k in range(3)])
            a,c=f(nin),f(nout);c=a+(c-a)*ln*rng.uniform(.75,1.1);up=1 if lv=='1' or c[2]>a[2] else -1
            S.append([a+(c-a)*t+np.array([0,0,.0011*up*t*t]) for t in np.linspace(0,1,6)])
lash=tubes('Eyelashes',S,.00016,.00003,lm,True)
# brows
S=[]
for s in (1,-1):
    for _ in range(480):
        u=rng.random()**.9;x=.0125+u*.0415;zc=eL[2]+.0185+.0052*math.sin(min(u/.68,1)*math.pi/2)-(.011*((u-.68)/.32)**1.4 if u>.68 else 0);w=.0040*(1-u)**.45+.0007;z=zc+rng.uniform(-1,1)*w
        h=bvb.ray_cast(Vector((s*x,-.4,z)),Vector((0,1,0)))
        if h[0] is None: continue
        a=np.array(h[0]);no=np.array(h[1]);ang=(1.15-1.25*u+rng.normal(0,.12));l=rng.uniform(.0055,.0085)*(1-.35*u);dr=np.array([s*math.cos(ang),0,math.sin(ang)]);dr-=no*(dr@no);pts=[]
        for t in np.linspace(0,1,5):
            q0=a+dr*l*t+np.array([s*.0012*t*t,0,-.0016*t*t]);h2=bvb.find_nearest(Vector(q0));pts.append(np.array(h2[0])+np.array(h2[1])*(.0002+.0007*math.sin(math.pi*t)))
        S.append(pts)
brow=tubes('Eyebrows',S,.00011,.00003,hb,True)
# hair: swept into a high bun, curtain bangs
sid=sorted(grp('scalp'));sf=[f for f in F if all(v in set(sid) for v in f)];tri=[(f[0],f[1],f[2]) for f in sf]+[(f[0],f[2],f[3]) for f in sf if len(f)==4]
ar=np.array([np.linalg.norm(np.cross(P[c]-P[a],P[d]-P[a])) for a,c,d in tri]);ar/=ar.sum();C=np.array([0,-.035,eL[2]+.035]);bun=np.array([0,.045,P[sid][:,2].max()+.006]);bd=bun-C;bd/=np.linalg.norm(bd)
print('scalp box',P[sid].min(0).round(3),P[sid].max(0).round(3),'bun',bun)
def surf(d):
    h=bvb.ray_cast(Vector(C),Vector(d));return (np.array(h[0])-C)@d if h[0] is not None else .095
def sl(a,c,t):
    w=math.acos(np.clip(a@c,-1,1));return a if w<1e-4 else (math.sin((1-t)*w)*a+math.sin(t*w)*c)/math.sin(w)
S=[];clump=rng.normal(0,1,(400,3))
for i in rng.choice(len(tri),9000,p=ar):
    a,c,d=tri[i];u,v=rng.random(2)
    if u+v>1:u,v=1-u,1-v
    q0=P[a]+u*(P[c]-P[a])+v*(P[d]-P[a]);d0=q0-C;d0/=np.linalg.norm(d0);end=bd+rng.normal(0,.05,3);end/=np.linalg.norm(end);cl=clump[int((math.atan2(d0[0],-d0[1])+math.pi)*30)%400]
    lift=rng.uniform(.001,.0065);pts=[]
    for t in np.linspace(0,.96,10):
        e=sl(d0,end,t);pts.append(C+e*(surf(e)+.0008+lift*math.sin(math.pi*min(t*1.15,1))**.6+.0012*cl[0]*math.sin(math.pi*t)))
    pts+=[pts[-1]*.45+(bun+np.array([0,0,.004]))*.55+rng.normal(0,.004,3),bun+np.array([0,0,.012])+rng.normal(0,.007,3)]
    S.append(pts)
hair=tubes('Hair_swept',S,.00034,.00028,hb)
S=[]
for _ in range(2600):
    th=rng.uniform(0,2*math.pi);k=rng.integers(0,14);rb=.026*(1+.16*math.sin(k*2.4));tilt=rng.normal(0,.35);ph=rng.uniform(0,2*math.pi);rr0=.015+.004*rng.random();pts=[];ln=rng.uniform(1.6,3.2);wv=rng.uniform(1.2,2.2)
    for t in np.linspace(0,1,14):
        a=th+ln*t;bq=ph+wv*t*math.pi;R=rb*.72+rr0*math.cos(bq);pts.append(bun+np.array([R*math.cos(a),R*math.sin(a)*.95,rr0*1.15*math.sin(bq)+.012+tilt*.006*math.cos(a)])+rng.normal(0,.0007,3))
    S.append(pts)
for _ in range(60):                                                     # loose ends
    a=rng.uniform(0,2*math.pi);s0=bun+np.array([.032*math.cos(a),.032*math.sin(a),.012]);dr=np.array([math.cos(a),math.sin(a),rng.uniform(-.2,.9)]);S.append([s0+dr*.03*t*rng.uniform(.9,1.1)+np.array([0,0,-.02*t*t]) for t in np.linspace(0,1,7)])
hbun=tubes('Hair_bun',S,.00034,.0002,hb)
S=[];ztop=P[sid][P[sid][:,1]<-.08][:,2].max();hl=[i for i in sid if P[i][1]<np.quantile(P[sid][:,1],.12)];hz=P[hl]
print('front hairline',hz.min(0).round(3),hz.max(0).round(3))
for s in (1,-1):
    for _ in range(1500):
        x0=abs(rng.normal(0,.017));nr=[i for i in sid if abs(P[i][0]-s*x0)<.012 and P[i][1]<-.04];h=bvb.ray_cast(Vector((s*x0,-.4,min(P[i][2] for i in nr)+rng.uniform(-.001,.012))),Vector((0,1,0))) if nr else (None,)
        if h[0] is None: continue
        a=np.array(h[0]);u=min(x0/.034,1);ex=.052+.021*u+rng.normal(0,.0035);ez=eL[2]+.021+.005*rng.normal()+.006*u;pts=[];lift=rng.uniform(.006,.017)
        for t in np.linspace(0,1,14):
            x=a[0]+(s*ex-a[0])*(t**(1.75-.5*u));z=a[2]+(ez-a[2])*t+.004*math.sin(math.pi*t);y=a[1]+.034*t**2.2
            h2=bvb.find_nearest(Vector((x,y,z)));sp=np.array(h2[0]);no=np.array(h2[1]);pts.append(sp+no*(.0015+lift*math.sin(math.pi*min(.12+.88*t,1))**.7+.0022*t))
        S.append(pts)
bang=tubes('Hair_curtain_bangs',S,.00030,.00008,hb)
bpy.data.objects.remove(old)
# scalp shade
bod.data.attributes.new('scalp','FLOAT','POINT').data.foreach_set('value',np.array([1. if i in set(sid) else 0. for i in bid],np.float32))
n=bod.data.materials[0].node_tree;p=n.nodes['Principled BSDF'];src=p.inputs['Base Color'].links[0].from_socket;n.links.new(mixc(n,at(n,'scalp').outputs['Fac'],src,(.03,.018,.012,1)),p.inputs['Base Color'])
# ---- set
rig.show_in_front=True;rig.data.display_type='STICK'
exec(open('stage.py').read())
bpy.ops.wm.save_as_mainfile(filepath='/workspace/sg/c.blend')
