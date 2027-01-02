"""mem.py [PART ...]: memory of a tiny render with parts of the stage left out."""
import sys, resource, bpy, numpy as np, time, os
from sculptkit import studio
import stage
def rss(): return int(open("/proc/self/statm").read().split()[1])*4096/1e9
bpy.ops.wm.read_factory_settings(use_empty=True)
s=studio.cycles((320,180),1); s.cycles.use_denoising=False
parts=sys.argv[1:]
if "notrees" in parts: stage._grow=lambda *a: None
if "nostrew" in parts: stage._strewn=lambda *a: None
t=time.time(); print("start",round(rss(),2)); stage.ground(); print("built",round(rss(),2),round(time.time()-t,1))
for name in ("ground","land"):
    if "no"+name in parts: bpy.data.objects.remove(bpy.data.objects[name])
    elif name in bpy.data.objects: m=bpy.data.objects[name].data; print(name,len(m.vertices),len(m.polygons))
if "ground" in bpy.data.objects: bpy.data.objects["ground"].modifiers["relief"].adaptive_pixel_size=20
stage.light(); n,v=("camera_whole",stage.CAMERAS["camera_whole"]); studio.camera(n,*v); t=time.time(); studio.shoot("/tmp/claude-0/s/175075497205/scratchpad/build/allosaurus_stage/pics/mem.png"); print("shot",round(time.time()-t,1),"peak",round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2),parts)
