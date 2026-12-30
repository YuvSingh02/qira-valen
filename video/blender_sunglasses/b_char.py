import boot,bpy,numpy as np,glob,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='/workspace/sg/a.blend')
bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
D='/workspace/sg/mh/mpfb2/src/mpfb/data/targets/'
b=bpy.data.objects['Human'];r=bpy.data.objects['Human.rig'];r.name='QiraRef_Rig'
import json
def tgt(path,w): T.load_target(b,D+path,weight=w)
for p,w in (('nose/nose-scale-horiz-decr.target.gz',.35),('nose/nose-scale-vert-decr.target.gz',.15),('chin/chin-width-decr.target.gz',.35),('mouth/mouth-scale-horiz-incr.target.gz',.2),('mouth/mouth-upperlip-volume-incr.target.gz',.1),('mouth/mouth-lowerlip-volume-incr.target.gz',.15),('eyes/r-eye-scale-incr.target.gz',.35),('eyes/l-eye-scale-incr.target.gz',.35),('hip/hip-scale-horiz-incr.target.gz',.35),('head/head-oval.target.gz',.4)):
    try: tgt(p,w)
    except Exception as e: print('skip',p,str(e)[:80])
# bake shape
kb=b.data.shape_keys.key_blocks;n=len(b.data.vertices)
co=np.empty(n*3);b.data.vertices.foreach_get('co',co);base=co.copy()
kb['Basis'].data.foreach_get('co',base);mix=base.copy();t=np.empty(n*3)
for k in kb[1:]:
    k.data.foreach_get('co',t);mix+=(t-base)*k.value
b.shape_key_clear();b.data.vertices.foreach_set('co',mix);b.data.update();P=mix.reshape(-1,3)
# expressions as named keys
import gzip
b.shape_key_add(name='Basis',from_mix=False)
def rd(path):
    d=np.zeros((n,3))
    for l in gzip.open(path,'rt'):
        s=l.split()
        if len(s)==4 and s[0].isdigit(): d[int(s[0])]=(float(s[1]),-float(s[3]),float(s[2]))
    return d*.1
U=D+'expression/units/caucasian/'
EX={'blink.L':['eye-left-closure'],'blink.R':['eye-right-closure'],'squint':['eye-left-slit','eye-right-slit'],'smile':['mouth-corner-puller'],'lip_press':['mouth-compression'],'brow_up':['eyebrows-left-up','eyebrows-right-up'],'brow_down':['eyebrows-left-down','eyebrows-right-down'],'lips_part':['mouth-parling'],'pout':['mouth-protusion']}
E={}
for k,fs in EX.items():
    d=sum(rd(U+f+'.target.gz') for f in fs);E[k]=d;s=b.shape_key_add(name=k,from_mix=False);s.value=0;s.data.foreach_set('co',(P+d).ravel());print(k,round(np.abs(d).max(),4))
bpy.data.objects.remove(bpy.data.objects['Cube']) if 'Cube' in bpy.data.objects else 0
np.savez('/workspace/sg/base.npz',P=P,**{'E_'+k:v for k,v in E.items()})
G={}
for g in b.vertex_groups: G[g.index]=g.name
W={}
for v in b.data.vertices:
    for q in v.groups:
        if q.weight>0: W.setdefault(G[q.group],[]).append((v.index,q.weight))
import pickle;pickle.dump(W,open('/workspace/sg/w.pkl','wb'))
F=[list(p.vertices) for p in b.data.polygons];pickle.dump(F,open('/workspace/sg/f.pkl','wb'))
B={q.name:(tuple(q.head_local),tuple(q.tail_local),[list(x) for x in q.matrix_local]) for q in r.data.bones};pickle.dump(B,open('/workspace/sg/b.pkl','wb'))
print({k:len(v) for k,v in W.items() if not k.startswith('joint')and ('helper' in k or k in('body','lips','scalp','ears','fingernails'))})
for k in ('head','eye.L','neck01','clavicle.L','upperarm01.L','lowerarm01.L','wrist.L','finger1-1.L','finger1-2.L','finger1-3.L','finger2-1.L','finger2-3.L','spine01','spine05'): print(k,np.round(B[k][0],3),np.round(B[k][1],3))
bpy.ops.wm.save_as_mainfile(filepath='/workspace/sg/b.blend')
