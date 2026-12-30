import bpy
bpy.ops.wm.open_mainfile(filepath='w_turn.blend');s=bpy.context.scene
for n in ('Floor','Backdrop'): bpy.data.objects.remove(bpy.data.objects[n],do_unlink=True)
r=s.render;r.film_transparent=True;r.resolution_x,r.resolution_y=432,768;r.use_motion_blur=False;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';s.cycles.samples=2;s.cycles.use_denoising=False;p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices();s.cycles.device='GPU'
for f in range(1,114,3): s.frame_set(f);r.filepath=f'/workspace/sg/al/{f:03d}.png';bpy.ops.render.render(write_still=True)
print('ALPHA_OK')
