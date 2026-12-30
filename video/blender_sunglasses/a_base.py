import boot,bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
m=T.get_default_macro_info_dict();print(m)
m.update(gender=0.0,age=0.5,muscle=.45,weight=.22,proportions=.75,height=.52,cupsize=.55,firmness=.7)
m['race']=dict(asian=.08,caucasian=.87,african=.05)
b=H.create_human(mask_helpers=True,detailed_helpers=True,extra_vertex_groups=True,feet_on_ground=True,scale=.1,macro_detail_dict=m)
r=H.add_builtin_rig(b,'default')
print(b.name,len(b.data.vertices),b.dimensions,r.name,[g.name for g in b.vertex_groups][:200])
print([k.name for k in b.data.shape_keys.key_blocks])
bpy.ops.wm.save_as_mainfile(filepath='/workspace/sg/a.blend')
