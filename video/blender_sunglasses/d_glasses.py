import bpy,bmesh,numpy as np,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
# glasses space: x = her left, y = back (towards her ears), z = up; origin = middle of the bridge, front of the frame
def build(HW,EY,TL,DROP):
    """HW half width at hinge, EY z of eye centre, TL distance front->ear top, DROP z of the ear contact"""
    gm=bpy.data.materials.new('Acetate_black');gm.use_nodes=True;p=gm.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.004,.004,.0045,1);p.inputs['Roughness'].default_value=.12;p.inputs['Coat Weight'].default_value=.6;p.inputs['Coat Roughness'].default_value=.03
    lm=bpy.data.materials.new('Lens_dark');lm.use_nodes=True;n=lm.node_tree;p=n.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.012,.013,.015,1);p.inputs['Roughness'].default_value=.02;p.inputs['Specular IOR Level'].default_value=.7
    tr=n.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.30,.28,.27,1);mx=n.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.62;n.links.new(tr.outputs[0],mx.inputs[1]);n.links.new(p.outputs[0],mx.inputs[2]);n.links.new(mx.outputs[0],n.nodes['Material Output'].inputs[0])
    mm=bpy.data.materials.new('Hinge_metal');mm.use_nodes=True;p=mm.node_tree.nodes['Principled BSDF'];p.inputs['Metallic'].default_value=1;p.inputs['Base Color'].default_value=(.75,.72,.66,1);p.inputs['Roughness'].default_value=.22
    wrap=lambda x:.9*x*x                                                     # face-form curve
    cx=.0368;bm=bmesh.new()
    def ring(s,g,seg=72):
        """soft-square, slightly cat-eye outline; g = outward growth"""
        o=[]
        for i in range(seg):
            a=2*math.pi*i/seg;c,q=math.cos(a),math.sin(a);e=2/3.1;x=math.copysign(abs(c)**e,c);z=math.copysign(abs(q)**e,q)
            w,h=.0282+g,.0200+g;up=max(z,0)
            X=x*w*(1+.03*up);Zz=z*h*(1.0 if z>0 else 1.02)+.0036*max(x,0)*up-.0022*max(-x,0)*up
            X-= .0020*max(-z,0)*(1 if x>0 else -1)*abs(x)
            o.append((s*(cx+X),Zz+EY))
        return o
    TH=.0042;holes=[]
    for s in (1,-1):
        O=ring(s,.0040);I=ring(s,-.0003);k=len(O);V={}
        for nm,R,y in (('of',O,0.),('if',I,0.),('ob',O,TH),('ib',I,TH)): V[nm]=[bm.verts.new((x,wrap(x)+y,z)) for x,z in R]
        for i in range(k):
            j=(i+1)%k
            for a,b in (('of','if'),('if','ib'),('ib','ob'),('ob','of')):
                q=[V[a][i],V[a][j],V[b][j],V[b][i]];bm.faces.new(q if s<0 else q[::-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new('Frame_front');bm.to_mesh(me);bm.free();front=bpy.data.objects.new('Sunglasses_front',me);bpy.context.scene.collection.objects.link(front);me.materials.append(gm)
    b=front.modifiers.new('bev','BEVEL');b.width=.0011;b.segments=3;b.limit_method='ANGLE'
    def sweep(name,path,wh,mat,nseg=12):
        """rounded bar along path; wh(t)->(half thickness, half height)"""
        bm=bmesh.new();rows=[];path=[Vector(p) for p in path];K=len(path)
        for i,pt in enumerate(path):
            t=(path[min(i+1,K-1)]-path[max(i-1,0)]).normalized();side=t.cross(Vector((0,0,1)));side=side.normalized() if side.length>.2 else Vector((1,0,0));up=side.cross(t).normalized();w,h=wh(i/(K-1));r=[]
            for j in range(nseg):
                a=2*math.pi*j/nseg;c,q=math.cos(a),math.sin(a);e=2/4.;r.append(bm.verts.new(pt+side*(w*math.copysign(abs(c)**e,c))+up*(h*math.copysign(abs(q)**e,q))))
            rows.append(r)
        for a,b in zip(rows,rows[1:]):
            for j in range(nseg): k=(j+1)%nseg;bm.faces.new((a[j],a[k],b[k],b[j]))
        bm.faces.new(rows[0][::-1]);bm.faces.new(rows[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);me.materials.append(mat);return o
    parts=[front]
    zb=EY+.0095;parts.append(sweep('Sunglasses_bridge',[(x,wrap(x)+TH/2+.0002,zb+.0024*(1-(x/.0105)**2)) for x in np.linspace(-.0105,.0105,11)],lambda t:(.0021,.0029),gm))
    zh=EY+.0125;xe=cx+.0282+.0025
    temples={}
    for s,nm in ((1,'L'),(-1,'R')):
        parts.append(sweep('Sunglasses_endpiece.'+nm,[(s*x,y,zh) for x,y in ((xe-.001,wrap(xe)+.0018),(xe+(HW-xe)*.55,wrap(xe)+.0021),(HW-.0006,wrap(xe)+.0040),(HW,wrap(xe)+.0085))],lambda t:(.0021,.0050-.0008*t),gm))
        y0=wrap(xe)+.0088;pts=[]
        for t in np.linspace(0,1,40):                                       # straight, then bends down behind the ear
            L=TL+.040;y=y0+t*(L-y0);k=max(0,(y-TL+.004)/.044);z=zh+(DROP-zh)*min(1,(y-y0)/(TL-y0))-.034*k**1.5;x=HW+.0012*math.sin(math.pi*min(1,y/TL))-.0045*k**1.3
            pts.append((s*x,y if k==0 else y-.006*k*k,z))
        temples[nm]=pts;parts.append(sweep('Sunglasses_temple.'+nm,pts,lambda t:(.0019,.0044-.0014*min(1,t*1.5)+.0010*max(0,(t-.72)/.28)),gm))
        bpy.ops.mesh.primitive_cylinder_add(radius=.0011,depth=.0066,location=(s*(HW-.0022),y0-.0004,zh));h=bpy.context.object;h.name='Sunglasses_hinge.'+nm;h.data.materials.append(mm);parts.append(h)
        # nose pads, moulded into the frame
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=20,ring_count=12,location=(s*.0096,.0088,EY-.0030));h=bpy.context.object;h.scale=(.0017,.0060,.0066);h.rotation_euler=(.12,0,s*-.30);h.name='Sunglasses_nosepad.'+nm;h.data.materials.append(gm);parts.append(h)
        bpy.ops.object.shade_smooth()
        # lens
        bm=bmesh.new();I=ring(s,.0002);c=bm.verts.new((s*cx,wrap(cx)+TH*.42-.0007,EY));rows=[[c]]
        for f in (.35,.7,1.): rows.append([bm.verts.new((s*cx+(x-s*cx)*f,wrap(s*cx+(x-s*cx)*f)+TH*.42-.0007*(1-f*f),EY+(z-EY)*f)) for x,z in I])
        k=len(I)
        for i in range(k):
            j=(i+1)%k;bm.faces.new((c,rows[1][i],rows[1][j]))
            for a,b in zip(rows[1:],rows[2:]): bm.faces.new((a[i],b[i],b[j],a[j]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new('Lens.'+nm);bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new('Sunglasses_lens.'+nm,me);bpy.context.scene.collection.objects.link(o);me.materials.append(lm);parts.append(o)
    return parts,temples
