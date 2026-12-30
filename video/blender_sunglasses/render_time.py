"""render_time.py BLEND OUTDIR START_SECOND FPS COUNT WIDTHxHEIGHT SAMPLES [ONLY,THESE,INDICES] : render any stretch at any frame rate (real time, in-between moments included)."""
import bpy,sys,time,os
A=sys.argv[1:];bpy.ops.wm.open_mainfile(filepath=A[0]);O=A[1];t0,F=float(A[2]),float(A[3]);n=int(A[4]);w,h=map(int,A[5].split('x'));sc=bpy.context.scene;p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for d in p.devices: d.use=d.type!='CPU'
sc.cycles.device='GPU';sc.cycles.samples=int(A[6]);r=sc.render;r.resolution_x,r.resolution_y,r.resolution_percentage=w,h,100;r.image_settings.file_format='PNG';r.use_persistent_data=True;r.motion_blur_shutter=.35*30/F;os.makedirs(O,exist_ok=True);s=time.time()
for k in ([int(x) for x in A[7].split(',')] if len(A)>7 else range(n)):
    f=1+(t0+k/F)*30;sc.frame_set(int(f+1e-6),subframe=max(0.,min(.999,f-int(f+1e-6))));r.filepath=f'{O}/{k+1:04d}.png';bpy.ops.render.render(write_still=True);print('FRAME',k,round(time.time()-s),flush=True)
print('RENDER_DONE',flush=True)
