"""w_dress.py : full-body character in the planned winter outfit (snow trousers, padded boots, cropped puffer, knit collar, earmuffs), no sunglasses. From g2.blend (face, hair, rig) and the MakeHuman source data. -> w.blend"""
import bpy,bmesh,numpy as np,pickle,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='g2.blend');sc=bpy.context.scene;ob=bpy.data.objects;rig=ob['QiraRef_Rig']
P=np.load('base.npz')['P'];W=pickle.load(open('w.pkl','rb'));F=pickle.load(open('f.pkl','rb'));B=pickle.load(open('b.pkl','rb'));bones=set(B)
for o in list(ob):
    if o.name.startswith(('Sunglasses','CTRL_s','CTRL_hi','CTRL_ha','CTRL_e','SEAT','PATH','GRIP','FINGERTIP','RELAXED','Top_','Wall','Window','Sky','Rim','Camera')): ob.remove(o,do_unlink=True)
for o in ob:
    if o.name!='CTRL_gaze': o.animation_data and o.type=='ARMATURE' and None
rig.animation_data.action=None if rig.animation_data else None
for b in rig.pose.bones:
    for c in list(b.constraints):
        if c.type in('IK','COPY_ROTATION'): b.constraints.remove(c)
    b.location=(0,0,0)
    if b.rotation_mode=='QUATERNION': b.rotation_quaternion=(1,0,0,0)
for o in ob:
    if o.type=='MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data_clear()
ob['CTRL_gaze'].animation_data_clear()
grp=lambda g:{i for i,w in W.get(g,[])}
inv=[{} for _ in range(len(P))]
for g,l in W.items():
    if g in bones:
        for i,w in l: inv[i][g]=w
def dom(i): return max(inv[i],key=inv[i].get) if inv[i] else ''
arms=('upperarm','lowerarm','wrist','finger','metacarpal');isarm=np.array([sum(w for g,w in d.items() if g.startswith(arms)) for d in inv])
# ---- skin only where it shows: head, neck, hands
bod=ob['Body_skin'];gn={g.index:g.name for g in bod.vertex_groups};k=bod.vertex_groups.new(name='show');rest=np.empty(len(bod.data.vertices)*3,np.float32);bod.data.attributes['rest'].data.foreach_get('vector',rest);rest=rest.reshape(-1,3)
for v in bod.data.vertices:
    g=max(v.groups,key=lambda q:q.weight,default=None);n=gn.get(g.group,'') if g else ''
    if n.startswith(('finger','metacarpal','wrist')) or (rest[v.index][2]>1.335 and abs(rest[v.index][0])<.12): k.add([v.index],1,'REPLACE')
m=bod.modifiers.new('show','MASK');m.vertex_group='show';bod.modifiers.move(len(bod.modifiers)-1,0)
def mat(name,col,ro,sheen=0,noise=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;p=n.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=ro;p.inputs['Sheen Weight'].default_value=sheen
    if noise: t=n.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=noise[0];b=n.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=noise[1];b.inputs['Distance'].default_value=.004;n.links.new(t.outputs[0],b.inputs['Height']);n.links.new(b.outputs[0],p.inputs['Normal'])
    return m
def shell(name,keep,fn,material,smooth=8,sub=2,back=.5):
    fs=[f for f in F if all(v in keep for v in f)];ids=sorted({v for f in fs for v in f});M={v:i for i,v in enumerate(ids)};Q=P[ids].copy();ff=[[M[v] for v in f] for f in fs]
    nb=[set() for _ in ids]
    for f in ff:
        for a,c in zip(f,f[1:]+f[:1]): nb[a].add(c);nb[c].add(a)
    nb=[list(x) for x in nb]
    for _ in range(smooth): Q=np.array([.45*Q[i]+.55*Q[l].mean(0) for i,l in enumerate(nb)])
    no=np.zeros_like(Q)
    for f in ff: a=np.cross(Q[f[1]]-Q[f[0]],Q[f[2]]-Q[f[0]]);no[f]+=a
    no/=np.linalg.norm(no,axis=1,keepdims=True)+1e-12
    for _ in range(4): no=np.array([.5*no[i]+.5*no[l].mean(0) for i,l in enumerate(nb)]);no/=np.linalg.norm(no,axis=1,keepdims=True)
    Q=Q+(P[ids]-Q)*(back if not callable(back) else np.array([back(P[i]) for i in ids])[:,None]);D=np.array([fn(ids[i],P[ids[i]]) for i in range(len(ids))]);Q=Q+no*D[:,None]
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in Q],[],ff);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=ob.new(name,me);sc.collection.objects.link(o);me.materials.append(material)
    for j,i in enumerate(ids):
        for g,w in inv[i].items(): (o.vertex_groups.get(g) or o.vertex_groups.new(name=g)).add([j],w,'REPLACE')
    a=o.modifiers.new('Armature','ARMATURE');a.object=rig;a.use_deform_preserve_volume=True;o.parent=rig
    s=o.modifiers.new('sub','SUBSURF');s.levels=1;s.render_levels=sub;t=o.modifiers.new('thick','SOLIDIFY');t.thickness=.006;t.offset=-1
    return o,ids
tg=grp('helper-tights');body=grp('body')
def along(i,p):  # 0..1 from shoulder to wrist
    s='L' if p[0]>0 else 'R';a,c=np.array(B['upperarm01.'+s][0]),np.array(B['wrist.'+s][0]);d=c-a;return float((p-a)@d/(d@d))
brown=mat('Snow_trousers_brown',(.075,.036,.020),.62,.1,(60,.15));cream=mat('Boot_cream',(.70,.62,.50),.55,.1,(90,.2));sole=mat('Sole_black',(.015,.015,.016),.6);red=mat('Puffer_red',(.42,.012,.022),.38,0,(35,.25));knit=mat('Knit_cream',(.74,.67,.56),.9,.3,(300,.4));fur=mat('Earmuff_fur',(.78,.70,.60),.95,.6,(240,.9));band=mat('Band_black',(.02,.02,.022),.45)
legs={i for i in tg if P[i][2]<1.03 and isarm[i]<.3 and P[i][2]>.20}
tr,_=shell('Snow_trousers',legs,lambda i,p:.007+.020*max(0,min(1,(.80-p[2])/.30))*max(0,min(1,(p[2]-.30)/.12)),brown,3)
def boot(i,p): return .024+.003*max(0,min(1,(p[2]-.10)/.06))+.006*math.cos(p[2]*2*math.pi/.062)*(1 if p[2]>.12 else 0)
ft={i for i in body if P[i][2]<.345 and isarm[i]<.1}
bt,bids=shell('Snow_boots',ft,boot,cream,170,2,lambda p:max(0,min(1,(p[2]-.09)/.06))*.8)
for s,sg in (('L',1),('R',-1)):  # smooth toe box over the toes
    q=[v.co.copy() for v in bt.data.vertices if v.co.x*sg>0 and v.co.z<.105];bm=bmesh.new();[bm.verts.new(c) for c in q];r_=bmesh.ops.convex_hull(bm,input=bm.verts[:]);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');me=bpy.data.meshes.new('Toecap.'+s);bm.to_mesh(me);bm.free();o=ob.new('Toecap.'+s,me);sc.collection.objects.link(o);me.materials.append(cream);o.parent=rig
    rm=o.modifiers.new('re','REMESH');rm.mode='VOXEL';rm.voxel_size=.006;rm.use_smooth_shade=True;sm_=o.modifiers.new('sm','SMOOTH');sm_.factor=.6;sm_.iterations=14;bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());n_=bpy.data.meshes.new_from_object(e);o.modifiers.clear();o.data=n_;[setattr(v,'co',v.co+v.normal*.003) for v in n_.vertices]
    f=o.vertex_groups.new(name='foot.'+s);t=[o.vertex_groups.new(name=f'toe{j}-1.{s}') for j in (1,2,3,4,5)];ty=B['toe1-1.'+s][0][1];a=o.modifiers.new('Armature','ARMATURE');a.object=rig
    for v in n_.vertices:
        w=max(0,min(1,(ty+.02-v.co.y)/.03));f.add([v.index],1-w,'REPLACE');[g.add([v.index],w/5,'REPLACE') for g in t]
for s,sg in (('L',1),('R',-1)):  # flat outsole that bends with the toes
    q=np.array([v.co for v in bt.data.vertices if v.co.x*sg>0 and v.co.z<.06]);y0,y1=q[:,1].min(),q[:,1].max();cx=q[:,0].mean();n=22;bm=bmesh.new();ring=[]
    for a in np.linspace(0,2*math.pi,n,endpoint=False):
        y=(y0+y1)/2+(y1-y0)/2*math.cos(a)*1.02;l=q[np.abs(q[:,1]-y)<.03];x=(l[:,0].max() if math.sin(a)>0 else l[:,0].min()) if len(l) else cx;x=x+(cx-x)*(1-abs(math.sin(a))**.55);ring.append((x,y))
    lo=[bm.verts.new((x,y,-.028)) for x,y in ring];hi=[bm.verts.new((x,y,.012)) for x,y in ring];bm.faces.new(lo[::-1]);bm.faces.new(hi)
    for i in range(n): bm.faces.new((lo[i],lo[(i+1)%n],hi[(i+1)%n],hi[i]))
    me=bpy.data.meshes.new('Sole.'+s);bm.to_mesh(me);o=ob.new('Sole.'+s,me);sc.collection.objects.link(o);me.materials.append(sole);o.parent=rig;a=o.modifiers.new('Armature','ARMATURE');a.object=rig
    f=o.vertex_groups.new(name='foot.'+s);t=[o.vertex_groups.new(name=f'toe{j}-1.{s}') for j in (1,2,3,4,5)];ty=B['toe1-1.'+s][0][1]
    for v in me.vertices:
        w=max(0,min(1,(ty+.02-v.co.y)/.03));f.add([v.index],1-w,'REPLACE');[g.add([v.index],w/5,'REPLACE') for g in t]
jk={i for i in tg if (P[i][2]>.905 and isarm[i]<.5) or (isarm[i]>=.5 and along(i,P[i])<1.0)}
def puff(i,p):
    if isarm[i]>=.5: t=along(i,p);return .010+.011*abs(math.sin(math.pi*t*8.5))**.6*min(1,(1.0-t)*12)
    z=p[2];return .013+.014*abs(math.sin(math.pi*(z-.905)/.066))**.6*min(1,(z-.905)/.02+.3)
ja,_=shell('Puffer_red',jk,puff,red,10)
# collar tubes: knit neck inside, padded jacket collar outside
def tube(name,z0,z1,r0,r1,material,puffy=0,open_=0):
    bm=bmesh.new();n=40;K=8;rows=[]
    c0=np.array([0,-.028,z0]);c1=np.array([0,-.050,z1])
    for k in range(K+1):
        t=k/K;c=c0+(c1-c0)*t;r=r0+(r1-r0)*t+puffy*abs(math.sin(2*math.pi*t));rows.append([bm.verts.new((c[0]+r*1.02*math.sin(a),c[1]-r*1.05*math.cos(a),c[2]-.022*math.cos(a)*(1-t*.6))) for a in np.linspace(open_,2*math.pi-open_,n+1 if open_ else n,endpoint=bool(open_))])
    for a,b in zip(rows,rows[1:]):
        m=len(a)
        for i in range(m if not open_ else m-1): bm.faces.new((a[i],a[(i+1)%m],b[(i+1)%m],b[i]))
    me=bpy.data.meshes.new(name);bm.to_mesh(me);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=ob.new(name,me);sc.collection.objects.link(o);me.materials.append(material);o.parent=rig;a=o.modifiers.new('Armature','ARMATURE');a.object=rig
    g1,g2=o.vertex_groups.new(name='spine01'),o.vertex_groups.new(name='neck01')
    for v in me.vertices: t=max(0,min(1,(v.co.z-z0)/(z1-z0)))*.6;g1.add([v.index],1-t,'REPLACE');g2.add([v.index],t,'REPLACE')
    s=o.modifiers.new('thick','SOLIDIFY');s.thickness=.010;s.offset=1;s=o.modifiers.new('sub','SUBSURF');s.levels=1;s.render_levels=2;return o
tube('Knit_neck',1.300,1.405,.062,.053,knit);tube('Puffer_collar',1.285,1.372,.088,.074,red,.008,.30)
# zip line
# ---- earmuffs on the head bone
hb=rig.data.bones['head'];ears=[i for i in body if 'ear' in ''.join(g for g in W if i in ())];EZ=float(B['eye.L'][0][2])
ez,ey=EZ-.012,-.035;xs=[P[i][0] for i in body if abs(P[i][2]-ez)<.03 and abs(P[i][1]-ey)<.02];hx=max(xs)
def onhead(o): 
    g=o.vertex_groups.new(name='head');g.add(list(range(len(o.data.vertices))),1,'REPLACE');a=o.modifiers.new('Armature','ARMATURE');a.object=rig;o.parent=rig
for sg in (1,-1):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=1);rng=np.random.default_rng(3)
    for v in bm.verts: r=1+rng.uniform(-.05,.05);v.co=Vector((sg*(hx+.012)+v.co.x*.026*r,ey+v.co.y*.046*r,ez+v.co.z*.048*r))
    me=bpy.data.meshes.new('Earmuff');bm.to_mesh(me);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=ob.new('Earmuff'+('.L' if sg>0 else '.R'),me);sc.collection.objects.link(o);me.materials.append(fur);onhead(o)
top=max(P[i][2] for i in body if abs(P[i][1]-ey)<.03 and abs(P[i][0])<.03);bm=bmesh.new();R=[]
for a in np.linspace(0,math.pi,33):
    x=(hx+.014)*math.cos(a);z=ez+(top+.016-ez)*math.sin(a)**.8;R.append([bm.verts.new((x*k,ey+dy,z+(k-1)*.5)) for k,dy in ((1,-.007),(1,.007),(1.035,.007),(1.035,-.007))])
for a,b in zip(R,R[1:]):
    for i in range(4): bm.faces.new((a[i],a[(i+1)%4],b[(i+1)%4],b[i]))
me=bpy.data.meshes.new('Earmuff_band');bm.to_mesh(me);bm.free();o=ob.new('Earmuff_band',me);sc.collection.objects.link(o);me.materials.append(band);onhead(o);print('head',hx,ez,top)
# ---- set: snowy terrace floor, plain backdrop, soft morning light, locked full-body camera
def area(name,loc,to,size,e,col):
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size,l.size_y=size;l.energy=e;l.color=col;o=ob.new(name,l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=14,location=(0,0,-.028));bpy.context.object.name='Floor';bpy.context.object.data.materials.append(mat('Floor',(.40,.36,.32),.8))
bpy.ops.mesh.primitive_plane_add(size=14,location=(0,3.2,3),rotation=(math.pi/2,0,0));bpy.context.object.name='Backdrop';bpy.context.object.data.materials.append(mat('Backdrop',(.50,.54,.58),.95))
area('Key',(-2.4,-2.6,2.9),(0,0,.95),(2.2,2.2),190,(1,.93,.84));area('Fill',(2.6,-2.6,1.8),(0,0,.9),(2.5,2.5),55,(.86,.93,1));area('Back',(1.2,2.2,2.8),(0,0,1.2),(1.4,1.4),60,(1,.95,.88))
cam=bpy.data.cameras.new('Cam');co=ob.new('Camera_full',cam);sc.collection.objects.link(co);cam.lens=50;cam.sensor_fit='VERTICAL';cam.sensor_height=36;co.location=(0,-2.72,.98);co.rotation_euler=(math.radians(87.6),0,0);sc.camera=co
r=sc.render;r.resolution_x,r.resolution_y=576,1024;r.resolution_percentage=100;sc.frame_start,sc.frame_end=1,81;sc.timeline_markers.clear()
ob['CTRL_gaze'].location=(0,-2.72,1.15)
bpy.ops.wm.save_as_mainfile(filepath='w.blend',compress=True);print('DRESS_OK')
