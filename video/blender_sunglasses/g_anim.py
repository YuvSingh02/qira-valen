"""g_anim.py IN.blend OUT.blend : 10-second continuity shot (300 frames, 30 fps) from the finished 5-second scene. Opening hold shortened, sunglasses action at its original speed, then slow lowering, 30 degree turn to the window, look back with a one-sided smirk."""
import bpy,math,os,sys,numpy as np
from mathutils import Vector,Quaternion,Euler
IN,OUT=sys.argv[-2:];bpy.ops.wm.open_mainfile(filepath=IN);sc=bpy.context.scene;ob=bpy.data.objects;rig=ob['QiraRef_Rig'];pb=rig.pose.bones
phi=lambda f:float(np.interp(f,[1,31,104,117,132,150],[1,16,89,110,121,160]))   # opening shorter, action unchanged, new grip 21 instead of 13 frames, release slower
def cv(idb):
    ad=idb.animation_data
    if not ad or not ad.action: return []
    try: return list(ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves)
    except Exception: return list(ad.action.fcurves)
ids=list(ob)+[o.data.shape_keys for o in ob if o.type=='MESH' and o.data.shape_keys]
def auto(c):
    for k in c.keyframe_points: k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
    c.update()
for i in ids:
    for c in cv(i):
        for k in c.keyframe_points: k.co.x=phi(k.co.x)
        auto(c)
        for m in c.modifiers:
            if m.type=='NOISE': m.frame_start,m.frame_end=1,81
def q(rx=0,ry=0,rz=0): return Euler((math.radians(rx),math.radians(ry),math.radians(rz)),'XYZ').to_quaternion()
def bq(b,rx=0,ry=0,rz=0): R=rig.data.bones[b].matrix_local.to_3x3();return (R.inverted()@q(rx,ry,rz).to_matrix()@R).to_quaternion()
def wipe(idb,path):
    ad=idb.animation_data;bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
    for c in [c for c in bag.fcurves if path in c.data_path]: bag.fcurves.remove(c)
def pose(b,keys):
    wipe(rig,f'"{b}"');p=None
    for f,v in sorted(keys):
        z=bq(b,*v)
        if p and p.dot(z)<0: z.negate()
        p=z;pb[b].rotation_quaternion=z;pb[b].keyframe_insert('rotation_quaternion',frame=f)
    [auto(c) for c in cv(rig) if f'"{b}"' in c.data_path]
E=300;ss=lambda f,a,b:(lambda t:t*t*(3-2*t))(max(0,min(1,(f-a)/(b-a))));turn=lambda f:ss(f,185,226)-ss(f,244,279)   # 0..1..0
br=lambda f:math.sin(2*math.pi*(f+7)/98);F=sorted(set(list(range(1,E+1,10))+[E]))
pose('spine03',[(f,(-.55*br(f)+.3,.25*math.sin(f/47),-.6*turn(f))) for f in F]);pose('spine02',[(f,(-.75*br(f),.35*math.sin(f/47+.4),.5*math.sin(f/61)-1.2*turn(f))) for f in F]);pose('spine01',[(f,(.55*br(f),0,.3*math.sin(f/55+1)-1.6*turn(f))) for f in F])
for s,sg in (('L',1),('R',-1)):
    lift=lambda f:float(np.interp(f,[1,19,43,63,89,115,150,181,E],[0,.5,6,9,8.5,7.5,2,-.6,-.6]));pose('clavicle.'+s,[(f,(0,-sg*(lift(f)+.8*br(f)),sg*.35*lift(f))) for f in sorted(set(F+[19,43,63,89,115]))])
# head: as before until the glasses sit, then calm, turn to the window (picture left), back
HEAD=[(1,(20,0,1.5)),(9,(20.6,.3,1.0)),(16,(19.5,.2,.6)),(35,(6.5,-.4,.2)),(51,(1.8,-.3,0)),(65,(3.0,0,0)),(78,(4.4,.2,0)),(91,(2.6,.3,0)),(103,(.4,.6,-.4)),(115,(-1.2,1.0,-.9)),(135,(-.6,.8,-.6)),(160,(.4,.3,.2)),(184,(.2,.2,.3)),
 (194,(.6,-.3,-4.0)),(206,(1.0,-1.2,-16.0)),(218,(.6,-1.8,-26.5)),(228,(.2,-1.9,-29.8)),(243,(.0,-1.7,-30.2)),(253,(.6,-1.2,-23.0)),(265,(1.2,-.2,-8.5)),(276,(1.0,.8,-1.4)),(286,(.4,1.6,.4)),(E,(-.2,2.0,.6))]
pose('head',[(f,tuple(.62*a for a in v)) for f,v in HEAD]);pose('neck02',[(max(1,f+2),tuple(.38*a for a in v)) for f,v in HEAD if f<E]+[(E,tuple(.38*a for a in HEAD[-1][1]))])
g=ob['CTRL_gaze'];wipe(g,'location')
for f,v in ((1,(0,-.44,1.20)),(10,(.006,-.44,1.205)),(20,(0,-.46,1.225)),(24,(0,-1.2,1.36)),(28,(0,-1.7,1.40)),(181,(0,-1.72,1.40)),(191,(-.95,-1.45,1.47)),(243,(-1.0,-1.40,1.47)),(252,(0,-1.72,1.40)),(E,(0,-1.72,1.40))): g.location=v;g.keyframe_insert('location',frame=f)
[auto(c) for c in cv(g)]
# hands: from the frame edge down to the sides, two seconds, slightly one after the other
for s,sg in (('L',1),('R',-1)):
    d=0 if s=='L' else 4;o=ob['RELAXED.'+s];Rr=o.rotation_quaternion.copy();R0=None
    c0=[c for c in cv(o) if 'rotation' in c.data_path];R0=Quaternion([c.evaluate(1) for c in sorted(c0,key=lambda c:c.array_index)]);wipe(o,'location');wipe(o,'rotation');p=None
    for f,l,r in ((112,(sg*.150,-.150,1.440),R0),(128+d,(sg*.150,-.196,1.392),q(8,0,sg*2)@R0),(143+d,(sg*.146,-.250,1.250),q(34,-sg*12,sg*4)@R0),(157+d,(sg*.150,-.252,1.085),q(66,-sg*34,sg*4)@R0),(170+d,(sg*.176,-.185,.935),q(100,-sg*52,sg*2)@R0),(183+d,(sg*.222,-.085,.850),q(122,-sg*62,0)@R0),(196+d,(sg*.226,-.060,.836),q(127,-sg*64,0)@R0),(E,(sg*.226,-.058,.838),q(127,-sg*64,0)@R0)):
        r=r.copy()
        if p and p.dot(r)<0: r.negate()
        p=r;o.location=l;o.rotation_quaternion=r;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
    [auto(c) for c in cv(o)]
    h=ob['CTRL_hand.'+s];wipe(h,'constraints["RELAXED"]');k=h.constraints['RELAXED']
    for f,v in ((1,0),(122+d//2,0),(139+d,1),(E,1)): k.influence=v;k.keyframe_insert('influence',frame=f)
    e=ob['CTRL_elbow.'+s];e.location=(sg*.46,.30,.80);e.keyframe_insert('location',frame=182+d);e.location=(sg*.44,.36,.82);e.keyframe_insert('location',frame=E);[auto(c) for c in cv(e)]
# one-sided smirk: the corner on her left (picture right) rises, the other hardly moves
body=ob['Body_skin'];sk=body.data.shape_keys;n=len(body.data.vertices);B=np.empty(n*3,np.float32);S=B.copy();sk.key_blocks['Basis'].data.foreach_get('co',B);sk.key_blocks['smile'].data.foreach_get('co',S);B=B.reshape(-1,3);D=S.reshape(-1,3)-B
w=np.clip((B[:,0]+.012)/.024,0,1);SM=os.environ.get('SMIRK','natural');w=(.16+.84*w*w*(3-2*w)) if SM=='natural' else (.02+.98*w*w*(3-2*w));m=sk.key_blocks.get('smirk') or body.shape_key_add(name='smirk',from_mix=False);m.data.foreach_set('co',(B+D*w[:,None]).ravel().astype(np.float32))
def shape(nm,keys):
    for o in ob:
        if o.type!='MESH' or not o.data.shape_keys: continue
        K=o.data.shape_keys;kb=K.key_blocks.get(nm)
        if not kb: continue
        if K.animation_data and K.animation_data.action: wipe(K,f'key_blocks["{nm}"]')
        for f,v in keys: kb.value=v;kb.keyframe_insert('value',frame=f)
        [auto(c) for c in cv(K) if f'"{nm}"' in c.data_path]
shape('smile',[(1,.30),(105,.30),(135,.26),(185,.22),(245,.22),(262,.20),(284,.16),(E,.16)] if SM=='natural' else [(1,.30),(105,.30),(135,.26),(185,.22),(245,.20),(262,.12),(284,.03),(E,.03)]);shape('smirk',[(1,0),(256,0),(268,.18),(284,.74),(E,.78)] if SM=='natural' else [(1,0),(256,0),(268,.22),(284,.88),(E,.92)]);shape('squint',[(1,0),(105,0),(262,.05),(286,.30),(E,.30)]);shape('brow_up',[(1,.08),(25,.05),(55,.08),(115,.05),(185,.05),(228,.10),(262,.06),(286,.16),(E,.16)])
# the window must not appear as a white mirror image in lenses and arms during the turn
ob['Window_daylight'].visible_glossy=False;ob['Rim'].visible_glossy=False
sc.frame_start,sc.frame_end=1,E;sc.timeline_markers.clear()
for f,t in ((1,'0.0s hold'),(16,'0.5s raise'),(61,'2.0s slide on'),(91,'3.0s adjust'),(121,'4.0s lower'),(181,'6.0s turn'),(241,'8.0s look back'),(262,'smirk')): sc.timeline_markers.new(t,frame=f)
sc.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True);print('G_OK')
