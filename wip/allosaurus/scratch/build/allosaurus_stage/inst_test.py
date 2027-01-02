import bpy, numpy as np, time, sys, resource
from mathutils import Matrix, Euler
from sculptkit import studio
bpy.ops.wm.read_factory_settings(use_empty=True)
s=studio.cycles((500,300),8)
mat=studio.plain_material("red",(0.5,0.1,0.05),0.6)
# an arrow-like asymmetrical child: long along x, flag in +y, tip up +z at the end
v=np.array([(0,0,0),(1,0,0),(1,0.3,0),(0,0.1,0),(1,0,0.4)],float)
me=studio.shape("child",v,[(0,1,2,3),(1,2,4)],mat,smooth=False)
quad=np.array([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)])
def faces(mats):
    out=[]
    for M in mats:
        M=np.array(M); out.append(quad@M[:3,:3].T+M[:3,3])
    return np.vstack(out),[tuple(range(4*i,4*i+4)) for i in range(len(mats))]
mats=[Matrix.Translation((2,1,0.5))@Euler((0.3,0.2,0.9)).to_matrix().to_4x4()@Matrix.Scale(1.7,4), Matrix.Translation((-1,0,0))@Matrix.Identity(4), Matrix.Translation((0,3,1))@Euler((1.2,-0.7,2.5)).to_matrix().to_4x4()@Matrix.Scale(0.4,4)]
v2,f2=faces(mats)
parent=studio.put(studio.shape("places",v2,f2,mat),(0,0,0))
child=bpy.data.objects.new("c",me); studio.stage().objects.link(child); child.parent=parent
parent.instance_type="FACES"; parent.use_instance_faces_scale=True; parent.instance_faces_scale=1.0; parent.show_instancer_for_render=False
dg=bpy.context.evaluated_depsgraph_get()
k=0
for inst in dg.object_instances:
    if inst.is_instance:
        M=np.array(inst.matrix_world); E=np.array(mats[k]); print(k, "max diff", np.abs(M-E).max().round(4)); 
        if np.abs(M-E).max()>1e-3: print(M.round(3)); print(E.round(3))
        k+=1
# nested in a collection
col=bpy.data.collections.new("tree")
studio.stage().objects.unlink(parent); studio.stage().objects.unlink(child)
col.objects.link(parent); col.objects.link(child)
for i in range(3):
    e=bpy.data.objects.new("t",None); e.instance_type="COLLECTION"; e.instance_collection=col; e.location=(10*i,0,0); studio.stage().objects.link(e)
dg=bpy.context.evaluated_depsgraph_get(); dg.update()
n=[i.object.name for i in dg.object_instances if i.is_instance]; print(len(n),n)
