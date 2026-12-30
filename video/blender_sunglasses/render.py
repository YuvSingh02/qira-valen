"""Render the 150 frames on the GPU (Cycles, OptiX) as PNG, then make the MP4."""
import bpy,sys,time
bpy.ops.wm.open_mainfile(filepath='/workspace/sg/f.blend');p=bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX','CUDA'):
    try: p.compute_device_type=t;p.get_devices();break
    except TypeError: pass
for d in p.devices: d.use=d.type!='CPU'
print([(d.name,d.type,d.use) for d in p.devices]);sc=bpy.context.scene;sc.cycles.device='GPU';sc.cycles.samples=int(sys.argv[1]);sc.render.image_settings.file_format='PNG';z=sys.argv[3] if len(sys.argv)>3 else '100'
if 'x' in z: sc.render.resolution_x,sc.render.resolution_y=map(int,z.split('x'));z=100  # percent or WIDTHxHEIGHT
sc.render.resolution_percentage=int(z);sc.render.use_persistent_data=True
D=sys.argv[4] if len(sys.argv)>4 else 'frames';a,b=(int(x) for x in sys.argv[2].split('-'));t0=time.time()
for f in range(a,b+1): sc.frame_set(f);sc.render.filepath=f'/workspace/sg/{D}/{f:04d}.png';bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t0),flush=True)
print('RENDER_DONE',flush=True)
