"""light_test.py OUT FILE.blend: several lights on a saved stage, without the relief."""
import sys,time,bpy
from PIL import Image, ImageDraw
from sculptkit import studio
out,file=sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=file)
s=bpy.context.scene; s.render.resolution_x,s.render.resolution_y=640,360; s.cycles.samples=10; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=0.05
bpy.data.objects["ground"].modifiers["relief"].show_render=False
variants=eval(open(sys.argv[3]).read())
ims=[]
for name,v in variants.items():
    t=time.time()
    for o in list(bpy.data.objects):
        if o.type=="LIGHT": bpy.data.objects.remove(o)
    studio.daylight(v["at"][0],v["at"][1],v["power"],v["sky"],v["color"],v.get("pale",0.8),v.get("width",0.6))
    n=next(n for n in s.world.node_tree.nodes if n.type=="TEX_SKY")
    for k in ("aerosol_density","ozone_density","air_density","altitude"):
        if k in v: setattr(n,k,v[k])
    if "hue" in v: next(n for n in s.world.node_tree.nodes if n.type=="HUE_SAT").inputs["Hue"].default_value=v["hue"]
    if "exposure" in v: s.view_settings.exposure=v["exposure"]
    studio.shoot(out+".one.png"); im=Image.open(out+".one.png").convert("RGB")
    px=lambda x,y: im.getpixel((int(x*640),int(y*360)))
    print(name,round(time.time()-t,1),"sky top",px(.25,.03),"sky low",px(.25,.30),"sand",px(.10,.64),"sand2",px(.75,.55),flush=True)
    ImageDraw.Draw(im).text((8,340),name,fill=(255,255,255)); ims.append(im)
studio.page([ims[i:i+2] for i in range(0,len(ims),2)]).save(out)
