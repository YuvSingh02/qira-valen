import boot,bpy,numpy as np,math,pickle
from mathutils import Vector,Matrix,Quaternion,Euler
import d_glasses,solve
from solve import hd,tl,un
bpy.ops.wm.open_mainfile(filepath='/workspace/sg/c.blend');sc=bpy.context.scene;rig=bpy.data.objects['QiraRef_Rig'];EZ=float(hd('eye.L')[2]);SEAT0=np.array([0,-.1515,EZ-.0005]);HW=.0768;TL=.1105;DR=.0094
def empty(n,typ='ARROWS',size=.03,parent=None):
    o=bpy.data.objects.new(n,None);o.empty_display_type=typ;o.empty_display_size=size;o.rotation_mode='QUATERNION';sc.collection.objects.link(o)
    if parent: o.parent=parent
    return o
# ---- glasses: control -> front + two hinges -> temples
parts,temp=d_glasses.build(HW,0,TL,DR);G=empty('CTRL_sunglasses','CUBE',.02);hinge={}
for s in 'LR':
    h=empty('CTRL_hinge.'+s,'PLAIN_AXES',.02,G);h.location=temp[s][0];hinge[s]=h
for o in parts:
    s=o.name[-1] if 'temple' in o.name else None
    if s: o.parent=hinge[s];o.matrix_parent_inverse=Matrix.Translation(-Vector(temp[s][0]))
    else: o.parent=G
# ---- arm IK
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT');eb=rig.data.edit_bones
for s in 'LR':
    a=eb.new('IK_upper.'+s);a.head,a.tail=hd('upperarm01.'+s),hd('lowerarm01.'+s);a.parent=eb['shoulder01.'+s];a.use_deform=False
    c=eb.new('IK_lower.'+s);c.head,c.tail=hd('lowerarm01.'+s),hd('wrist.'+s);c.parent=a;c.use_connect=True;c.use_deform=False
    pa=un(hd('lowerarm01.'+s)-hd('upperarm01.'+s));pf=un(hd('wrist.'+s)-hd('lowerarm01.'+s));nx=np.cross(pa,pf);a.align_roll(Vector(nx));c.align_roll(Vector(nx))
    for b,p in (('upperarm01','IK_upper'),('lowerarm01','IK_lower'),('lowerarm02','IK_lower'),('wrist','IK_lower')): eb[f'{b}.{s}'].use_connect=False;eb[f'{b}.{s}'].parent=eb[f'{p}.{s}']
bpy.ops.object.mode_set(mode='POSE');pb=rig.pose.bones
for b in pb: b.rotation_mode='QUATERNION'
ctl={};pole={}
for s in 'LR':
    c=ctl[s]=empty('CTRL_hand.'+s,'ARROWS',.05);p=pole[s]=empty('CTRL_elbow.'+s,'SPHERE',.02);sg=1 if s=='L' else -1;p.location=(sg*.52,.22,.80)
    c.matrix_world=Matrix([list(r) for r in solve.RM['wrist.'+s]])
    k=pb['IK_lower.'+s].constraints.new('IK');k.target=c;k.pole_target=p;k.chain_count=2;k.use_stretch=False
    k2=pb['wrist.'+s].constraints.new('COPY_ROTATION');k2.target=c
    best=None
    for ang in range(-180,180,15):
        k.pole_angle=math.radians(ang);bpy.context.view_layer.update();e=pb['IK_lower.'+s].head;d=(Vector((sg*.30,.02,1.05))-e).length
        if best is None or d<best[0]: best=(d,ang,tuple(e))
    k.pole_angle=math.radians(best[1]);print('pole',s,best)
    for b,f in (('lowerarm01',.28),('lowerarm02',.68)):
        pb[f'{b}.{s}'].rotation_mode='YXZ';dr=pb[f'{b}.{s}'].driver_add('rotation_euler',1).driver;v=dr.variables.new();v.name='tw';v.type='TRANSFORMS';t=v.targets[0];t.id=rig;t.bone_target='wrist.'+s;t.transform_type='ROT_Y';t.rotation_mode='SWING_TWIST_Y';t.transform_space='LOCAL_SPACE';dr.expression=f'tw*{f}'
bpy.ops.object.mode_set(mode='OBJECT')
# ---- finger poses (glasses space for the grips)
xe=.0368+.0282+.0025
def bar(s,y): p=temp[s];ys=np.array([q[1] for q in p]);return np.array([np.interp(y,ys,[q[k] for q in p]) for k in range(3)])
POSE={}
for s in 'LR':
    sg=1 if s=='L' else -1;M=np.array([sg,1,1.])
    c=bar(s,.036);c2=bar(s,.052)
    g=solve.solve(s,{1:(c+M*[-.0010,-.002,-.0040],un(M*[-.45,0,-.9]),1),2:(c+M*[.0014,.001,.0040],un(M*[.55,0,.83]),1),3:(c2+M*[.0021,0,.0015],un(M*[.93,0,.36]),.7)},M*[.128,-.004,-.092],M*[-.38,.20,.88],[(.75,.75,.35),(.85,.8,.4),(1.0,.9,.45),(1.05,.9,.45)],wback=M*[-.85,.18,-.35])
    a=solve.solve(s,{1:(M*[xe-.011,.0050,-.0178],un(M*[.55,-.1,-.83]),1),2:(M*[xe-.0045,.0052,.0210],un(M*[.55,0,.83]),1),3:(M*[HW+.0018,.0170,.0125],un(M*[.95,0,.30]),.6)},M*[.140,-.030,-.085],M*[-.50,.24,.82],[(.7,.6,.3),(.8,.75,.35),(1.0,.85,.4),(1.1,.9,.45)],wback=M*[-.76,.42,-.38])
    POSE[s]=dict(grip=g,adjust=a);print(s,'grip',g[2],round(g[3],2),'wrist',g[0][:3,3].round(3),'adjust',a[2],round(a[3],2),a[0][:3,3].round(3))
pickle.dump(dict(POSE={s:{k:(v[0],v[1]) for k,v in d.items()} for s,d in POSE.items()},SEAT0=SEAT0),open('pose.pkl','wb'))
sc['seat0']=list(SEAT0);bpy.ops.wm.save_as_mainfile(filepath='/workspace/sg/e.blend')
