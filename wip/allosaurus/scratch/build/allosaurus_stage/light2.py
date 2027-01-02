"""light2.py OUT FILE.blend VARIANTS.txt VIEW [BOX ...]: lights whose sky looks other than it lights. Prints mean tones of boxes x0,x1,y0,y1 in parts of the picture."""
import sys,time,bpy,numpy as np
from PIL import Image, ImageDraw
from sculptkit import studio
import stage
out,file,txt,view=sys.argv[1:5]; boxes=[tuple(float(k) for k in b.split(",")) for b in sys.argv[5:]]
bpy.ops.wm.open_mainfile(filepath=file)
s=bpy.context.scene; s.render.resolution_x,s.render.resolution_y=640,360; s.cycles.samples=10; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=0.05
bpy.data.objects["ground"].modifiers["relief"].show_render=False
if view in stage.CAMERAS: studio.camera("test",*stage.CAMERAS[view])
else:
    at,rest=view.split(":"); studio.camera("test",tuple(float(k) for k in at.split(",")),*[float(k) for k in rest.split(",")])
ims=[]
for name,v in eval(open(txt).read()).items():
    t=time.time()
    for o in list(bpy.data.objects):
        if o.type=="LIGHT": bpy.data.objects.remove(o)
    studio.daylight(v["at"][0],v["at"][1],v["power"],v["sky"],v["color"],v.get("pale",0.8),v.get("width",0.6))
    w=s.world; nodes,links=w.node_tree.nodes,w.node_tree.links; kind=lambda k: next(n for n in nodes if n.type==k)
    for k in ("aerosol_density","ozone_density","air_density","altitude"):
        if k in v: setattr(kind("TEX_SKY"),k,v[k])
    kind("HUE_SAT").inputs["Hue"].default_value=v.get("hue",0.5)
    if "lit" in v:
        math=studio.math(w); path=nodes.new("ShaderNodeLightPath"); seen=math("MAXIMUM",path.outputs["Is Camera Ray"],path.outputs["Is Glossy Ray"])
        links.new(math("MULTIPLY_ADD",seen,v["pale"]-v["lit_pale"],v["lit_pale"]),kind("HUE_SAT").inputs["Saturation"])
        links.new(math("MULTIPLY_ADD",seen,v["sky"]-v["lit"],v["lit"]),kind("BACKGROUND").inputs["Strength"])
    if "exposure" in v: s.view_settings.exposure=v["exposure"]
    studio.shoot(out+".one.png"); im=Image.open(out+".one.png").convert("RGB"); a=np.asarray(im).astype(float)
    print(name,round(time.time()-t,1),[a[int(y0*360):int(y1*360),int(x0*640):int(x1*640)].reshape(-1,3).mean(0).round().astype(int).tolist() for x0,x1,y0,y1 in boxes],flush=True)
    ImageDraw.Draw(im).text((8,340),name,fill=(255,255,255)); ims.append(im)
studio.page([ims[i:i+2] for i in range(0,len(ims),2)]).save(out)
