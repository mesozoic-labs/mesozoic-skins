import bpy
print(bpy.app.version_string)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine="CYCLES"
print([p.identifier for p in s.cycles.bl_rna.properties if 'dic' in p.identifier or 'adapt' in p.identifier or 'sub' in p.identifier or 'feature' in p.identifier])
me=bpy.data.meshes.new("a"); me.from_pydata([(0,0,0),(1,0,0),(1,1,0),(0,1,0)],[],[(0,1,2,3)])
o=bpy.data.objects.new("a",me); s.collection.objects.link(o)
m=o.modifiers.new("fine","SUBSURF")
for p in m.bl_rna.properties:
    if p.identifier in ('rna_type',): continue
    print(p.identifier, p.type, getattr(m,p.identifier,None), [e.identifier for e in p.enum_items] if p.type=='ENUM' else '')
print([p.identifier for p in o.cycles.bl_rna.properties] if hasattr(o,'cycles') else None)
mat=bpy.data.materials.new("x")
print("disp", mat.displacement_method, [e.identifier for e in mat.bl_rna.properties['displacement_method'].enum_items])
n=mat.node_tree.nodes.new("ShaderNodeTexGabor")
print([ (i.name,i.type) for i in n.inputs],[o_.name for o_ in n.outputs], n.gabor_type)
v=mat.node_tree.nodes.new("ShaderNodeTexVoronoi")
print([ (i.name,i.type) for i in v.inputs],[o_.name for o_ in v.outputs], v.feature)
sk=mat.node_tree.nodes.new("ShaderNodeTexSky")
print(sk.sky_type,[e.identifier for e in sk.bl_rna.properties['sky_type'].enum_items])
for p in sk.bl_rna.properties:
    if p.identifier in ('air_density','dust_density','aerosol_density','ozone_density','altitude','sun_disc','sun_elevation','sun_size','sun_intensity'): print(p.identifier, getattr(sk,p.identifier))
