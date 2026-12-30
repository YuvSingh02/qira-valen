"""w_set.py ANIM.blend FRAME OUT.png WxH SAMPLES : the same person and camera on a block model of the snowy Aspen terrace (own design), as composition for the start photo"""
import bpy,sys,math,numpy as np
from mathutils import Vector
A=sys.argv[-5:];bpy.ops.wm.open_mainfile(filepath=A[0]);sc=bpy.context.scene;ob=bpy.data.objects;ob.remove(ob['Backdrop'],do_unlink=True);ob.remove(ob['Floor'],do_unlink=True);rng=np.random.default_rng(4)
def mat(n,c,r=.8): m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;return m
wood=mat('deck',(.23,.135,.075));wood2=mat('timber',(.20,.105,.05));snow=mat('snow',(.86,.89,.94),.6);stone=mat('stone',(.33,.31,.29));bark=mat('aspen',(.72,.70,.64));dark=mat('mark',(.05,.045,.04));rock=mat('mountain',(.38,.44,.54));fir=mat('fir',(.05,.085,.07))
def box(x0,x1,y0,y1,z0,z1,m): bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));o=bpy.context.object;o.scale=(x1-x0,y1-y0,z1-z0);o.data.materials.append(m);return o
for i in range(-16,17): box(i*.14-.066,i*.14+.066,-3.4,1.75,-.07,-.028,wood)
for x,w in ((-1.0,.7),(.9,.5)): box(x-w/2,x+w/2,1.25,1.75,-.028,.03,snow)   # snow left at the railing
box(-3,3,1.62,1.72,.88,.95,wood2);box(-3,3,1.60,1.74,.95,1.0,snow);box(-3,3,1.64,1.70,.12,.17,wood2)
for x in np.arange(-2.95,3,.16): box(x-.012,x+.012,1.655,1.685,.17,.88,wood2)
for x in (-1.45,.62): box(x-.05,x+.05,1.62,1.72,-.03,.95,wood2)
for r in range(12):                                                        # chalet wall, right edge of the picture
    for k in range(5): z=r*.22;y=-.2+k*.42+(r%2)*.2;box(.86+rng.uniform(-.01,.01),1.2,y+.005,y+.41,z-.03,z+.18,stone)
box(.80,1.25,-.3,2.0,2.05,2.25,wood2);box(-3,3,-.6,1.9,2.55,2.7,wood2)
bpy.ops.mesh.primitive_plane_add(size=120,location=(0,62,-.8));bpy.context.object.data.materials.append(snow)
for x,y,r in ((-1.9,4.4,.09),(-1.15,5.6,.08),(-.55,7.2,.09),(.42,6.0,.085),(.95,5.0,.09),(1.6,7.5,.1),(-2.6,7.0,.1),(-.1,9.5,.09),(-1.6,9.0,.09),(1.3,10,.1)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=9,location=(x,y,3.4),rotation=(rng.normal(0,.02),rng.normal(0,.02),0));bpy.context.object.data.materials.append(bark)
    for z in np.arange(-.5,6,.38): bpy.ops.mesh.primitive_cube_add(size=1,location=(x+rng.uniform(-.4,.4)*r,y-r*.93,z+rng.uniform(-.1,.1)));o=bpy.context.object;o.scale=(r*rng.uniform(.5,1.1),.03,.03);o.data.materials.append(dark)
for x,y,h in ((-9,30,7),(-5,34,8),(6,32,8),(10,29,7),(2,40,7),(-13,38,9),(14,38,9)): bpy.ops.mesh.primitive_cone_add(radius1=1.8,depth=h,location=(x,y,h/2-1));bpy.context.object.data.materials.append(fir)
for x,y,h,w in ((-26,110,34,40),(8,120,44,48),(40,115,34,40),(-60,120,36,45)): bpy.ops.mesh.primitive_cone_add(vertices=9,radius1=w,depth=h,location=(x,y,h/2-3),rotation=(0,0,x));bpy.context.object.data.materials.append(rock);bpy.ops.mesh.primitive_cone_add(vertices=9,radius1=w*.62,depth=h*.62,location=(x,y-1.5,h*.69-3),rotation=(0,0,x));bpy.context.object.data.materials.append(snow)
l=bpy.data.lights.new('Sun','SUN');l.energy=3.0;l.angle=.05;l.color=(1,.88,.72);o=ob.new('Sun',l);sc.collection.objects.link(o);o.rotation_euler=(math.radians(62),0,math.radians(-48))
bg=sc.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.55,.70,.95,1);bg.inputs[1].default_value=.75
for n in ('Key','Fill','Back'): ob[n].data.energy*=.45
w,h=map(int,A[3].split('x'));r=sc.render;r.resolution_x,r.resolution_y=w,h;r.use_motion_blur=False;r.image_settings.file_format='PNG';r.filepath=A[2];sc.cycles.samples=int(A[4]);sc.frame_set(int(A[1]));p=bpy.context.preferences.addons['cycles'].preferences
try: p.compute_device_type='OPTIX';p.get_devices();[setattr(d,'use',d.type!='CPU') for d in p.devices];sc.cycles.device='GPU'
except TypeError: sc.cycles.device='CPU'
bpy.ops.render.render(write_still=True);print('SET_OK')
