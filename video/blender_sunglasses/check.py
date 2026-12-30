"""Every frame: clipping (glasses in face/ear, fingers in glasses, fingers in face) and distance of thumb/index pad to the glasses."""
import bpy,numpy as np,pickle,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='f.blend');sc=bpy.context.scene;ob=bpy.data.objects
for o in ob:
    for m in o.modifiers:
        if m.type=='SUBSURF': m.levels=0;m.show_viewport=False
import solve
bod=ob['Body_skin'];rest=np.empty(len(bod.data.vertices)*3,np.float32);bod.data.attributes['rest'].data.foreach_get('vector',rest);rest=rest.reshape(-1,3)
gi={g.name:g.index for g in bod.vertex_groups};dom=[]
for v in bod.data.vertices: g=max(v.groups,key=lambda q:q.weight,default=None);dom.append(bod.vertex_groups[g.group].name if g else '')
dom=np.array(dom);hand=np.array([d.startswith('finger') or d.startswith('metacarpal') or d.startswith('wrist') for d in dom]);arm=np.array([('arm0' in d) for d in dom]);isface=~hand&~arm&(rest[:,2]>1.38)
pads={(s,f):int(np.argmin(np.linalg.norm(rest-solve.setup(s)[f]['pad'],axis=1))) for s in 'LR' for f in (1,2,3)}
fc=[tuple(p.vertices) for p in bod.data.polygons];ff=[f for f in fc if all(isface[i] for i in f)]
hf=[f for f in fc if all(hand[i] for i in f)]
parts=[o for o in ob if o.name.startswith('Sunglasses')]
def ev(o,dg):
    e=o.evaluated_get(dg);m=e.to_mesh();n=len(m.vertices);a=np.empty(n*3,np.float32);m.vertices.foreach_get('co',a);M=np.array(e.matrix_world);a=a.reshape(-1,3)@M[:3,:3].T+M[:3,3];f=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();return a,f
def depth(bv,pts,mx=.02):
    """how far points are inside a closed-ish surface (mm)"""
    r=0;w=None
    for p in pts:
        h=bv.find_nearest(Vector(p),mx)
        if h[0] is not None:
            d=(Vector(p)-h[0]).dot(h[1])
            if -d>r and (Vector(p)-h[0]).length<mx: r=-d;w=p
    return r*1000,w
out=[];step=int(sys.argv[1]) if len(sys.argv)>1 else 3
prev=None
for f in (list(range(1,151,step)) if step<100 else range(60,122)):
    sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();A,_=ev(bod,dg)
    bf=BVHTree.FromPolygons([tuple(x) for x in A],ff);V=[];GF=[]
    row=dict(f=f)
    for o in parts:
        a,g=ev(o,dg);n=len(V);V+=[tuple(x) for x in a];GF+=[tuple(i+n for i in q) for q in g]
        if 'hinge' in o.name: continue
        d,w=depth(bf,a[::3] if len(a)>900 else a)
        if d>row.get('gf',(0,))[0]: row['gf']=(round(d,1),o.name.replace('Sunglasses_',''),None if w is None else tuple(np.round(w,3)))
    bg=BVHTree.FromPolygons(V,GF);hv=A[hand];d,w=depth(bg,hv,.004);row['hg']=round(d,1);d,w=depth(bf,hv,.02);row['hf']=(round(d,1),None if w is None else tuple(np.round(w,3)))
    row['pad']=[round(bg.find_nearest(Vector(A[pads[(s,q)]]))[3]*1000,1) for s in 'LR' for q in (1,2,3)];out.append(row)
    print(f,'glasses in head',row.get('gf',0),'| hand in glasses',row['hg'],'| hand in face',row['hf'],'| pads',row['pad'],flush=True)
