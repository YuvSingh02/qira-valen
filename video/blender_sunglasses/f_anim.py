import os
V=[float(x) for x in os.environ.get('V','14,18.2,10.5,5,0,0').split(',')]
import bpy,pickle,math,sys,numpy as np
from mathutils import Matrix,Vector,Quaternion,Euler
bpy.ops.wm.open_mainfile(filepath='/workspace/sg/e.blend');D=pickle.load(open('pose.pkl','rb'));sc=bpy.context.scene;ob=bpy.data.objects;rig=ob['QiraRef_Rig'];pb=rig.pose.bones;G=ob['CTRL_sunglasses'];S0=Vector(D['SEAT0']);vl=bpy.context.view_layer
rng=np.random.default_rng(3)
def empty(n,parent=None,size=.03,typ='PLAIN_AXES'):
    o=bpy.data.objects.new(n,None);o.empty_display_size=size;o.empty_display_type=typ;o.rotation_mode='QUATERNION';sc.collection.objects.link(o);o.parent=parent;return o
def curves(o):
    a=o.animation_data.action
    try: return list(a.layers[0].strips[0].channelbag(o.animation_data.action_slot).fcurves)
    except Exception: return list(a.fcurves)
def key(o,path,f,v=None,index=-1):
    if v is not None: setattr(o,path,v)
    o.keyframe_insert(path,index=index,frame=f)
def ease(o,path=None,mode='AUTO_CLAMPED'):
    for c in curves(o):
        if path and path not in c.data_path: continue
        for k in c.keyframe_points: k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type=mode
def q(rx=0,ry=0,rz=0): return Euler((math.radians(rx),math.radians(ry),math.radians(rz)),'XYZ').to_quaternion()
# local rotation of a bone given as a rotation in character space (x = nod, z = turn, y = tilt)
def bq(b,rx=0,ry=0,rz=0): R=rig.data.bones[b].matrix_local.to_3x3();return (R.inverted()@q(rx,ry,rz).to_matrix()@R).to_quaternion()
# ================= sunglasses path (free motion, then handed over to the seat on her head)
seat=empty('SEAT_on_head',size=.02);seat.parent=rig;seat.parent_type='BONE';seat.parent_bone='head';hb=rig.data.bones['head'];seat.matrix_parent_inverse=(hb.matrix_local@Matrix.Translation((0,hb.length,0))).inverted()
free=empty('PATH_sunglasses',size=.03,typ='CUBE')
#        frame  x      y      z      pitch(back up +) roll yaw
KEY=[(1,  .000,-.292,1.205,-12,  .0, 1.0),(16, .001,-.293,1.2075,-11,-.6, .4),(31,.001,-.292,1.206,-10.5,-.3,.2),
     (39, .001,-.302,1.222,-9.0,-.1,.0),(52,.0015,-.322,1.335,-3,.6,-.4),(64,.001,-.304,1.442,3,.5,-.2),(75,.0005,-.270,1.4755,8.5,.1,.0),
     (82, .000,-.240,1.4815,V[0],.0,.0),(91,.000,-.196,1.4855+V[4],V[1],.0,.0),(98,.000,-.1660,1.4940+V[5],V[2],.0,.0),(103,.000,S0.y-.002,S0.z+.0028,2.8,.0,.0),(108,.000,S0.y,S0.z,.0,.0,.0)]
for f,x,y,z,p,r,w in KEY: key(free,'location',f,(x,y,z));key(free,'rotation_quaternion',f,q(p,r,w))
ease(free)
c=G.constraints.new('COPY_TRANSFORMS');c.target=free;c.name='free path'
c=G.constraints.new('COPY_TRANSFORMS');c.target=seat;c.name='on head'
for f,v in ((1,0),(93,0),(107,1)): c.influence=v;c.keyframe_insert('influence',frame=f)
# seat: settles, then is nudged up by the fingertips
for f,(dy,dz,p,r) in {106:(0,0,0,0),116:(0,-.0004,0,0),121:(-.0006,.0030,-1.6,.25),124:(-.0004,.0026,-1.2,.1),128:(0,.0036,-1.5,-.2),132:(.0002,.0010,-.2,0),137:(0,.0006,0,0)}.items(): key(seat,'location',f,(S0.x,S0.y+dy,S0.z+dz));key(seat,'rotation_quaternion',f,q(p,r,0))
ease(seat)
# temples flex open while they pass the temples of her head
for s,sg in (('L',1),('R',-1)):
    h=ob['CTRL_hinge.'+s]
    for f,a in ((1,.8),(60,.8),(78,V[3]),(96,V[3]),(106,0)): key(h,'rotation_quaternion',f,q(0,0,-sg*a))
    ease(h)
# ================= body: breathing, posture, head
def pose(b,keys):
    for f,v in keys: pb[b].rotation_quaternion=bq(b,*v);pb[b].keyframe_insert('rotation_quaternion',frame=f)
br=lambda f:math.sin(2*math.pi*(f-8)/98)                              # about 18 breaths a minute
F=list(range(1,151,12))+[150]
pose('spine03',[(f,(-.55*br(f)+.3,.25*math.sin(f/47),0)) for f in F]);pose('spine02',[(f,(-.75*br(f),.35*math.sin(f/47+.4),.5*math.sin(f/61))) for f in F]);pose('spine01',[(f,(.55*br(f),0,.3*math.sin(f/55+1))) for f in F])
for s,sg in (('L',1),('R',-1)):
    lift=lambda f:float(np.interp(f,[1,34,58,78,104,130,150],[0,.5,6,9,8.5,7.5,0]))
    pose('clavicle.'+s,[(f,(0,-sg*(lift(f)+.8*br(f)),sg*.35*lift(f))) for f in sorted(set(F+[34,58,78,104,130]))])
HEAD=[(1,(20,0,1.5)),(18,(21,.4,1.0)),(31,(19.5,.2,.6)),(50,(6.5,-.4,.2)),(66,(1.8,-.3,0)),(80,(3.0,0,0)),(93,(4.4,.2,0)),(106,(2.6,.3,0)),(118,(.4,.6,-.4)),(130,(-1.4,1.2,-1.2)),(142,(-3.2,2.0,-2.6)),(150,(-3.6,2.2,-3.0))]
pose('head',[(f,tuple(.62*a for a in v)) for f,v in HEAD]);pose('neck02',[(f-1 if f>1 else 1,tuple(.38*a for a in v)) for f,v in HEAD])
# ================= eyes: at the glasses, then at the camera
gz=empty('CTRL_gaze',size=.03,typ='SPHERE')
for f,v in ((1,(0,-.44,1.20)),(20,(.006,-.44,1.205)),(35,(0,-.46,1.225)),(39,(0,-1.2,1.36)),(43,(0,-1.7,1.40)),(150,(0,-1.72,1.40))): key(gz,'location',f,v)
ease(gz)
for s in 'LR': k=pb['eye.'+s].constraints.new('DAMPED_TRACK');k.target=gz;k.track_axis='TRACK_Y'
face=[o for o in ob if o.type=='MESH' and o.data.shape_keys]
def shape(n,keys):
    for o in face:
        k=o.data.shape_keys.key_blocks.get(n)
        if not k: continue
        for f,v in keys: k.value=v;k.keyframe_insert('value',frame=f)
        for c in curves(o.data.shape_keys):
            for p in c.keyframe_points: p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
for s,o in (('L',0),('R',0)):
    lid=[(1,.42),(13,.42),(15,.75),(17,1),(19,.72),(22,.43),(33,.41),(36,.6),(38,1),(40,.6),(43,.06),(70,.05),(77,.10),(80,.7),(82,1),(84,.8),(88,.22),(98,.18),(112,.08),(124,.06),(126,.8),(127.5,1),(130,.5),(133,.08),(150,.10)]
    shape('blink.'+s,lid)
shape('smile',[(1,.30),(34,.30),(60,.30),(100,.30),(120,.32),(136,.40),(146,.48),(150,.48)]);shape('squint',[(1,0),(120,0),(140,.25),(150,.28)]);shape('lip_press',[(1,0),(70,0),(84,.18),(100,.05),(150,0)]);shape('brow_up',[(1,.08),(40,.05),(70,.08),(92,.10),(108,.08),(128,.05),(142,.22),(150,.24)]);shape('lips_part',[(1,0),(150,0)])
# ================= hands
def loc_keys(o,ks):
    for f,l,r in ks: key(o,'location',f,l);key(o,'rotation_quaternion',f,r)
    ease(o)
for s,sg in (('L',1),('R',-1)):
    h=ob['CTRL_hinge.'+s];gr=empty('GRIP.'+s,h,.02);Mg=Matrix([list(r) for r in D['POSE'][s]['grip'][0]]);Mg=Matrix.Translation(-h.location)@Mg;gr.matrix_local=Mg
    ad=empty('FINGERTIP_ADJUST.'+s,G,.02);ad.matrix_local=Matrix([list(r) for r in D['POSE'][s]['adjust'][0]])
    A0=ad.location.copy();R0=ad.rotation_quaternion.copy();out=Vector((sg*.026,-.026,-.004))
    lag=0 if s=='L' else 2
    loc_keys(ad,[(100,A0+out,q(0,0,sg*4)@R0),(110+lag,A0+out*.85+Vector((sg*.004,-.006,0)),q(0,0,sg*3)@R0),(117+lag,A0,R0),(132+lag//2,A0,R0),(138+lag,A0+Vector((sg*.022,-.016,-.012)),q(0,0,sg*6)@R0)])
    lo=empty('RELAXED.'+s,None,.04);Mr=Matrix([list(r) for r in D['POSE'][s]['grip'][0]]);Rr=Mr.to_quaternion()
    # lowering: outward-down arc, still settling at the last frame
    loc_keys(lo,[(130,Vector((sg*.150,-.150,1.440)),Rr),(138,Vector((sg*.176,-.225,1.360)),q(14,0,sg*2)@Rr),(144,Vector((sg*.180,-.265,1.185)),q(52,-sg*22,sg*4)@Rr),(150,Vector((sg*.150,-.245,1.050)),q(88,-sg*52,sg*4)@Rr),(157,Vector((sg*.142,-.225,.995)),q(98,-sg*58,sg*4)@Rr)])
    c=ob['CTRL_hand.'+s]
    for t in (gr,ad,lo): k=c.constraints.new('COPY_TRANSFORMS');k.target=t;k.name=t.name.split('.')[0]
    a,l=c.constraints[1],c.constraints[2]
    for f,v in ((1,0),(105,0),(114+lag,1)): a.influence=v;a.keyframe_insert('influence',frame=f)
    for f,v in ((1,0),(133+lag//2,0),(142+lag//2,1)): l.influence=v;l.keyframe_insert('influence',frame=f)
    p=ob['CTRL_elbow.'+s]
    for f,v in ((1,(sg*.50,.18,.78)),(34,(sg*.50,.17,.78)),(60,(sg*.56,-.18,.74)),(80,(sg*.60,-.30,.86)),(104,(sg*.60,-.24,.84)),(132,(sg*.60,-.24,.82)),(150,(sg*.50,.12,.76))): key(p,'location',f,v)
    ease(p)
    # fingers
    gp,ap=D['POSE'][s]['grip'][1],D['POSE'][s]['adjust'][1]
    ident=Quaternion((1,0,0,0));rel={n:Quaternion(gp[n]).slerp(ident,.35 if '1-' in n[:9] and n.startswith('finger1') else .48) for n in gp}
    opn={n:Quaternion(gp[n]).slerp(ident,.28) for n in gp}
    for n in gp:
        b=pb[n];fi=int(n[6]);dl=(fi-1)*.6 if fi>1 else 0
        ks=[(1,Quaternion(gp[n])),(104,Quaternion(gp[n])),(110+dl+lag,Quaternion(opn[n]).slerp(Quaternion(ap[n]),.35)),(117+lag,Quaternion(ap[n])),(132+lag//2,Quaternion(ap[n])),(138+dl+lag//2,Quaternion(ap[n]).slerp(rel[n],.6)),(147+dl,rel[n])]
        if fi in (4,5):                                                # free fingers never freeze completely
            for f in (20,45,70,88): ks.append((f,Quaternion(gp[n]).slerp(ident,float(rng.uniform(0,.10)))))
        pr=None
        for f,v in sorted(ks,key=lambda t:t[0]):
            v=v.copy()
            if pr and pr.dot(v)<0: v.negate()
            pr=v;b.rotation_quaternion=v;b.keyframe_insert('rotation_quaternion',frame=f)
for c in curves(rig):
    for k in c.keyframe_points: k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
def norm_quats(o):
    pass
# tiny natural tremor on the path, so nothing is mathematically still
for c in curves(free):
    if 'location' in c.data_path: m=c.modifiers.new('NOISE');m.scale=26;m.strength=.0012;m.phase=c.array_index*31+5;m.use_restricted_range=True;m.frame_start=1;m.frame_end=96;m.blend_in=6;m.blend_out=16
# top follows the skin at the neck
sh=ob['Top_ivory_tee'];g=sh.vertex_groups.new(name='neck_fit')
for v in sh.data.vertices:
    w=max(0,min(1,(v.co.z-1.225)/.04))*max(0,min(1,(.155-abs(v.co.x))/.03))
    if w>0: g.add([v.index],w,'REPLACE')
m=sh.modifiers.new('neck_fit','SHRINKWRAP');m.target=ob['Body_skin'];m.wrap_method='NEAREST_SURFACEPOINT';m.wrap_mode='ABOVE_SURFACE';m.offset=.0026;m.vertex_group='neck_fit';sh.modifiers.move(len(sh.modifiers)-1,1)
g=sh.vertex_groups.new(name='sleeve_fit')
import solve as _s
for v in sh.data.vertices:
    k='L' if v.co.x>0 else 'R';a=_s.hd('upperarm01.'+k);d=_s.hd('lowerarm01.'+k)-a;L=np.linalg.norm(d);t=(np.array(v.co)-a)@d/L/L;w=max(0,min(1,(t-.12)/.22)) if abs(v.co.x)>.17 else 0
    if w>0: g.add([v.index],w,'REPLACE')
m=sh.modifiers.new('sleeve_fit','SHRINKWRAP');m.target=ob['Body_skin'];m.wrap_method='NEAREST_SURFACEPOINT';m.wrap_mode='OUTSIDE_SURFACE';m.offset=.0020;m.vertex_group='sleeve_fit';sh.modifiers.move(len(sh.modifiers)-1,2)
for f,n in ((1,'0.0s hold'),(31,'1.0s raise'),(76,'2.5s slide on'),(106,'3.5s adjust'),(136,'4.5s lower')): sc.timeline_markers.new(n,frame=f)
co=bpy.data.collections;C={k:co.new(k) for k in ('Character','Sunglasses','Controls','Set')}
for k in C.values(): sc.collection.children.link(k)
for o in list(sc.collection.objects):
    k='Sunglasses' if o.name.startswith('Sunglasses') else 'Controls' if o.type=='EMPTY' else 'Character' if (o.type=='ARMATURE' or o.parent==rig or o.name.startswith('Eye')) else 'Set'
    C[k].objects.link(o);sc.collection.objects.unlink(o)
# lenses: almost opaque from the first frame, so they do not change from see-through to black
n=bpy.data.materials['Lens_dark'].node_tree.nodes
for k in n:
    if k.type=='MIX_SHADER': k.inputs[0].default_value=.93
    if k.type=='BSDF_TRANSPARENT': k.inputs[0].default_value=(.12,.115,.11,1)
sc.cycles.device='GPU';sc.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath='/workspace/sg/f.blend',compress=True)
