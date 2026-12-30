"""Arms of the glasses as a transparent layer at the video size; her head and the front of the glasses hide what is behind them. layer.py BLEND OUT LAG FROM TO SCALE% [WIDTHxHEIGHT FPS]"""
import bpy,sys,json,numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);O=sys.argv[2];WW,HH=map(int,(sys.argv[7] if len(sys.argv)>7 else '480x848').split('x'));FPS=float(sys.argv[8]) if len(sys.argv)>8 else 24.;lag,a,b,S=float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]);sc=bpy.context.scene;ob=bpy.data.objects;bod=ob['Body_skin']
gn={g.index:g.name for g in bod.vertex_groups};vg=bod.vertex_groups.new(name='head_only')
for v in bod.data.vertices:
    g=max(v.groups,key=lambda q:q.weight,default=None);n=gn.get(g.group,'') if g else ''
    if not n.startswith(('finger','metacarpal','wrist','lowerarm','upperarm')): vg.add([v.index],1,'REPLACE')
m=bod.modifiers.new('head_only','MASK');m.vertex_group='head_only';bod.modifiers.move(len(bod.modifiers)-1,0)
G=ob['CTRL_sunglasses']
for o in ob:
    if o.type not in('MESH','CURVE','CURVES'): continue
    t='temple' in o.name.lower()
    if t: print('arm',o.name)
    elif o==bod or o.name.startswith('Sunglasses'): o.is_holdout=True
    else: o.hide_render=True
r=sc.render;r.film_transparent=True;r.resolution_x,r.resolution_y=WW,HH;r.resolution_percentage=S;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for d in p.devices: d.use=d.type!='CPU'
sc.cycles.device='GPU';sc.cycles.samples=64;sc.cycles.use_denoising=False;sc.cycles.max_bounces=3;r.use_persistent_data=True;sc.camera.data.dof.use_dof=False
J={};
for k in range(a,b+1):
    t=max(1,min(150,1+(k-lag)*30/FPS));sc.frame_set(int(t),subframe=t%1);dg=bpy.context.evaluated_depsgraph_get();M=G.evaluated_get(dg).matrix_world
    J[k]=[[round(p.x*WW,2),round((1-p.y)*HH,2)] for p in (w2c(sc,sc.camera,M@Vector((x,0,z))) for x,z in ((-.0768,.012),(.0768,.012),(-.0768,-.015),(.0768,-.015)))]
    if S>0: r.filepath=f'{O}/{k:03d}.png';bpy.ops.render.render(write_still=True)
json.dump(J,open(O+'/corners.json','w'));print('LAYER_OK')
