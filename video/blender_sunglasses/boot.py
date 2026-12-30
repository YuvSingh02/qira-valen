import bpy,os,sys,shutil,importlib
p=bpy.utils.user_resource('EXTENSIONS',path='user_default',create=True)
d=os.path.join(p,'mpfb')
if not os.path.exists(d): shutil.copytree('/workspace/sg/mh/mpfb2/src/mpfb',d)
