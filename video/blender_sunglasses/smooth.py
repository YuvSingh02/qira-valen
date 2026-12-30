import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='f.blend');sc=bpy.context.scene;r=bpy.data.objects['QiraRef_Rig'];G=bpy.data.objects['CTRL_sunglasses'];T={k:[] for k in('glasses','wrist.L','wrist.R','elbow.L','elbow.R','index.L','index.R','head','wristrot.L','wristrot.R')}
for f in range(1,151):
    sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();e=r.evaluated_get(dg).pose.bones;T['glasses'].append(G.evaluated_get(dg).matrix_world.translation[:])
    for s in 'LR': T['wrist.'+s].append(e['wrist.'+s].head[:]);T['elbow.'+s].append(e['IK_lower.'+s].head[:]);T['index.'+s].append(e['finger2-3.'+s].tail[:]);T['wristrot.'+s].append((e['wrist.'+s].matrix.to_3x3().col[0]*.1)[:])
    T['head'].append(e['head'].tail[:])
for k,v in T.items():
    v=np.array(v)*1000;s=np.linalg.norm(np.diff(v,axis=0),axis=1);a=np.linalg.norm(np.diff(v,2,axis=0),axis=1);j=np.argsort(-a)[:5]+2;print(k,'max speed mm/frame',s.max().round(1),'at',s.argmax()+1,'| biggest changes',[(int(x),round(float(a[x-2]),1)) for x in j])
