"""layer10.py BLEND OUT FPS COUNT WIDTHxHEIGHT LAG_SECONDS SAMPLES MODE [PICTURES] : MODE arms = arms only, MODE glasses = whole glasses. Transparent, her head hides what is behind it. Also writes the outline of front, lenses and hinges for every picture (track3d.json)."""
import bpy,sys,json,os,numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
A=sys.argv[1:];bpy.ops.wm.open_mainfile(filepath=A[0]);O=A[1];FPS=float(A[2]);N=int(A[3]);WW,HH=map(int,A[4].split('x'));lag=float(A[5]);sc=bpy.context.scene;ob=bpy.data.objects;bod=ob['Body_skin'];os.makedirs(O,exist_ok=True);mode=A[7];UP=int(A[8]) if len(A)>8 else N
gn={g.index:g.name for g in bod.vertex_groups};vg=bod.vertex_groups.new(name='head_only')
for v in bod.data.vertices:
    g=max(v.groups,key=lambda q:q.weight,default=None);n=gn.get(g.group,'') if g else ''
    if not n.startswith(('finger','metacarpal','wrist','lowerarm','upperarm')): vg.add([v.index],1,'REPLACE')
m=bod.modifiers.new('head_only','MASK');m.vertex_group='head_only';bod.modifiers.move(len(bod.modifiers)-1,0);G=ob['CTRL_sunglasses']
for o in ob:
    if o.type not in('MESH','CURVE','CURVES'): continue
    if o.name.startswith('Sunglasses'): o.is_holdout=mode=='arms' and 'temple' not in o.name
    elif o==bod: o.is_holdout=True
    else: o.hide_render=True
r=sc.render;r.film_transparent=True;r.resolution_x,r.resolution_y,r.resolution_percentage=WW,HH,100;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';p=bpy.context.preferences.addons['cycles'].preferences
try: p.compute_device_type='OPTIX';p.get_devices();[setattr(d,'use',d.type!='CPU') for d in p.devices];sc.cycles.device='GPU'
except TypeError: sc.cycles.device='CPU'
sc.cycles.samples=int(A[6]);sc.cycles.use_denoising=False;sc.cycles.max_bounces=3;r.use_persistent_data=True;sc.camera.data.dof.use_dof=False;r.motion_blur_shutter=.35*30/FPS
def outline(o):  # points of a mesh in the space of the glasses, thinned
    v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v);return v.reshape(-1,3)
def loc(o): return np.array(G.matrix_world.inverted()@o.matrix_world)
sc.frame_set(1);P={}
for n in ('Sunglasses_front','Sunglasses_lens.L','Sunglasses_lens.R'): M=loc(ob[n]);a=outline(ob[n]);P[n]=(a@M[:3,:3].T+M[:3,3])[::max(1,len(a)//400)]
P['hinge']=np.array([[-.0768,0,.012],[.0768,0,.012]]);J=[]
for k in range(N):
    f=max(1,min(sc.frame_end,1+(k/FPS-lag)*30));sc.frame_set(int(f+1e-6),subframe=max(0,min(.999,f-int(f+1e-6))));dg=bpy.context.evaluated_depsgraph_get();M=G.evaluated_get(dg).matrix_world;C=sc.camera
    J.append({n:[[round((q:=w2c(sc,C,M@Vector(x))).x*WW,2),round((1-q.y)*HH,2)] for x in a.tolist()] for n,a in P.items()})
    if mode!='none' and k<UP: r.filepath=f'{O}/{k:04d}.png';bpy.ops.render.render(write_still=True)
json.dump(J,open(O+'/track3d.json','w'));print('LAYER_OK',flush=True)
