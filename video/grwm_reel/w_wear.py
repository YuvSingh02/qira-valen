"""w_wear.py : every outfit stage and every held item on the full-body character -> v.blend (runs w_dress.py first)"""
import bpy,numpy as np,math
from mathutils import Matrix,Vector
def ev(o,dg):
    e=o.evaluated_get(dg);m=e.to_mesh();v=np.array([e.matrix_world@q.co for q in m.vertices]);f=[list(p.vertices) for p in m.polygons];e.to_mesh_clear();return v,f
bpy.ops.wm.open_mainfile(filepath='g2.blend');s_=bpy.context.scene;s_.frame_set(290);dg_=bpy.context.evaluated_depsgraph_get();r_=bpy.data.objects['QiraRef_Rig'].evaluated_get(dg_);hm=r_.matrix_world@r_.pose.bones['head'].matrix;T_=np.array(r_.data.bones['head'].matrix_local@hm.inverted());GL=[]
for o in bpy.data.objects:
    if o.type=='MESH' and o.name.startswith('Sunglasses'): v,f=ev(o,dg_);GL.append((o.name,(T_@np.c_[v,np.ones(len(v))].T).T[:,:3],f))
exec(open('w_dress.py').read().replace("bpy.ops.wm.save_as_mainfile(filepath='w.blend',compress=True);",''))
k2=bod.vertex_groups.new(name='showl')
for v in bod.data.vertices:
    g=max(v.groups,key=lambda q:q.weight,default=None);n=gn.get(g.group,'') if g else ''
    if n.startswith(('finger','metacarpal','wrist')) or (rest[v.index][2]>1.335 and abs(rest[v.index][0])<.12) or (rest[v.index][2]>1.30 and abs(rest[v.index][0])<.12): k2.add([v.index],1,'REPLACE')
ivory=mat('Ivory_top',(.80,.76,.68),.85,.2,(260,.25));grey=mat('Grey_shorts',(.36,.36,.37),.9,.2,(200,.2));oat=mat('Oat_socks',(.55,.46,.35),.95,.3,(220,.5));gb=mat('Glasses_black',(.012,.012,.013),.25);knit2=mat('Knit_body',(.74,.67,.56),.9,.3,(160,.5))
shell('Top_ivory',{i for i in jk if P[i][2]<1.352 or isarm[i]>=.5},lambda i,p:.007,ivory,3);shell('Knit_body',jk,lambda i,p:.018,knit2,14)
shell('Shorts',{i for i in tg if .72<P[i][2]<1.03 and isarm[i]<.3},lambda i,p:.014+.010*max(0,(.88-p[2])/.16),grey,8)
shell('Socks',{i for i in ft if P[i][2]<.27},lambda i,p:.007,oat,20,2,.3)
sk=ob['Body_skin'].data.materials[0];shell('Legs_skin',{i for i in body if .06<P[i][2]<.84 and isarm[i]<.2},lambda i,p:.001,sk,1,2,.8)
for n,v,f in GL:
    me=bpy.data.meshes.new('W_'+n);me.from_pydata([tuple(x) for x in v],[],f);o=ob.new('W_'+n,me);sc.collection.objects.link(o);me.materials.append(gb);onhead(o)
# ---- held items: one empty each, meshes relative to where the hands hold them
bpy.context.view_layer.update();dg_=bpy.context.evaluated_depsgraph_get()
def prop(name,parts,org,fn=lambda v:v):
    e=ob.new(name,None);sc.collection.objects.link(e)
    for i,(v,f,m) in enumerate(parts):
        me=bpy.data.meshes.new(f'{name}.{i}');me.from_pydata([tuple(x) for x in fn(v.copy())-np.array(org)],[],f);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=ob.new(f'{name}.{i}',me);sc.collection.objects.link(o);me.materials.append(m);o.parent=e
def g(n): v,f=ev(ob[n],dg_);return v,f,ob[n].data.materials[0]
tv=g('Snow_trousers');zt=tv[0][:,2].max()
def flat(v): v[:,1]=(v[:,1]+.02)*.55;v[:,0]*=1.02;v[:,2]=zt+(v[:,2]-zt)*.9;return v
prop('P_trousers',[tv],(0,0,zt-.02),flat)
for s,sg in (('L',1),('R',-1)):
    ps=[]
    for n in ('Snow_boots','Toecap.'+s,'Sole.'+s):
        v,f,m=g(n)
        if n=='Snow_boots': keep=v[:,0]*sg>0;ix=np.cumsum(keep)-1;f=[[int(ix[a]) for a in q] for q in f if all(keep[a] for a in q)];v=v[keep]
        ps.append((v,f,m))
    c=ps[0][0];t=c[c[:,2]>c[:,2].max()-.02].mean(0);prop('P_boot.'+s,ps,(t[0],t[1],c[:,2].max()-.02))
def jac(v):
    for sg in (1,-1):
        a=v[:,0]*sg;w=np.clip((a-.16)/.05,0,1);th=math.radians(38)*w;x=a-.165;z=v[:,2]-1.33;nx=x*np.cos(th)+z*np.sin(th);nz=-x*np.sin(th)+z*np.cos(th);k=a>.16;v[k,0]=sg*(.165+nx[k]);v[k,2]=1.33+nz[k]
    v[:,1]=(v[:,1]+.02)*.6;return v
prop('P_jacket',[g('Puffer_red'),g('Puffer_collar')],(0,0,1.335),jac)
prop('P_muffs',[g('Earmuff.L'),g('Earmuff.R'),g('Earmuff_band')],(0,ey,ez))
va=np.concatenate([v for n,v,f in GL if 'temple' not in n]);co=(va.max(0)+va.min(0))/2;prop('P_glasses',[(v,f,gb) for n,v,f in GL],co)
bpy.ops.wm.save_as_mainfile(filepath='v.blend',compress=True);print('WEAR_OK',co)
