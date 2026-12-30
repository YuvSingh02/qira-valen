import bpy,sys
bpy.ops.wm.open_mainfile(filepath='w_turn.blend');s=bpy.context.scene;s.camera.location=(.0107,-3.004,.98)
for n in ('Floor','Backdrop'): bpy.data.objects.remove(bpy.data.objects[n],do_unlink=True)
r=s.render;r.film_transparent=True;r.resolution_x,r.resolution_y=864,1536;r.use_motion_blur=False;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';s.cycles.samples=32;p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices();s.cycles.device='GPU'
for n,f in (('s15',13),('s16',97)): s.frame_set(f);r.filepath=f'/workspace/sg/reelB/ref/{n}.png';bpy.ops.render.render(write_still=True)
print('TREF_OK')
