# load a glb with Blender's importer; save vertices (m), faces, uv per corner and the colour texture
import bpy, sys, numpy as np
src,dst=sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
print([ (o.name,len(o.data.vertices),len(o.data.polygons)) for o in obs])
V=[];F=[];U=[];n=0
for o in obs:
    me=o.data; me.calc_loop_triangles()
    v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    M=np.array(o.matrix_world); v=v@M[:3,:3].T+M[:3,3]
    t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3)
    l=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',l); l=l.reshape(-1,3)
    uv=np.zeros((len(me.loops),2),np.float32)
    if me.uv_layers: u=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',u); uv=u.reshape(-1,2)
    V.append(v);F.append(t+n);U.append(uv[l]);n+=len(v)
V=np.concatenate(V);F=np.concatenate(F);U=np.concatenate(U)
tex=None
for im in bpy.data.images:
    print('image',im.name,tuple(im.size),im.colorspace_settings.name)
    if im.size[0]>0 and tex is None and 'sRGB' in im.colorspace_settings.name:
        a=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],4)[...,:3]; tex=(np.clip(a,0,1)*255).astype(np.uint8)
print('bbox',V.min(0),V.max(0))
np.savez(dst,v=V,f=F,uv=U,tex=tex if tex is not None else np.zeros((1,1,3),np.uint8))
