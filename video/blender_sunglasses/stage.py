# soft daylight set, camera, render settings
def _m(name,col,ro):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=ro;return m
bpy.ops.mesh.primitive_plane_add(size=8,location=(0,1.9,1),rotation=(math.pi/2,0,0));w=bpy.context.object;w.name='Wall_plaster';w.data.materials.append(_m('Warm_plaster',(.40,.335,.265),.95))
def area(name,loc,to,size,e,col):
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size,l.size_y=size;l.energy=e;l.color=col;o=bpy.data.objects.new(name,l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
area('Window_daylight',(-1.7,-1.5,2.0),(0,0,1.3),(1.6,1.9),84,(1,.955,.89));area('Sky_fill',(1.9,-1.6,1.6),(0,0,1.2),(2.,2.),11,(.84,.92,1.));area('Rim',(1.1,1.2,2.2),(0,0,1.45),(.7,1.),20,(1,.95,.88))
wd=bpy.data.worlds.new('Daylight');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.75,.85,1,1);wd.node_tree.nodes['Background'].inputs[1].default_value=.35
cam=bpy.data.cameras.new('Cam');co=bpy.data.objects.new('Camera_static',cam);sc.collection.objects.link(co);cam.lens=70;cam.sensor_fit='VERTICAL';cam.sensor_height=36;co.location=(0,-1.72,1.335);co.rotation_euler=(math.radians(89),0,0);cam.dof.use_dof=True;cam.dof.focus_distance=1.60;cam.dof.aperture_fstop=5.6;sc.camera=co
r=sc.render;r.resolution_x,r.resolution_y,r.fps,r.film_transparent=1080,1920,30,False;sc.frame_start,sc.frame_end=1,150;r.engine='CYCLES';c=sc.cycles;c.samples=96;c.use_denoising=True;c.max_bounces=6;r.use_motion_blur=True;r.motion_blur_shutter=.35;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
