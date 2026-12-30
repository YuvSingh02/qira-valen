import bpy,sys
def shot(path,scale=40,s=24,border=None,frame=None):
    sc=bpy.context.scene;sc.render.resolution_percentage=scale;sc.cycles.samples=s;sc.cycles.use_denoising=True;sc.render.filepath=path;sc.render.image_settings.file_format='JPEG'
    if frame: sc.frame_set(frame)
    r=sc.render;r.use_border=border is not None;r.use_crop_to_border=True
    if border: r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=border
    bpy.ops.render.render(write_still=True)
