import sys,time,resource,bpy,numpy as np
from sculptkit import studio
import stage
px,off,size,view=float(sys.argv[1]),float(sys.argv[2]),tuple(int(k) for k in sys.argv[3].split("x")),sys.argv[4]
peak=lambda: round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=studio.cycles(size,4)
s.cycles.offscreen_dicing_scale=off
t=time.time(); bed=stage.ground(); print("ground",round(time.time()-t,1),"peak",peak(), len(bed.data.vertices))
bed.modifiers["relief"].adaptive_pixel_size=px
stage.light(); studio.camera("c",*stage.CAMERAS[view])
t=time.time(); studio.shoot("pics/dice.png"); print("ARGS",sys.argv[1:],"time",round(time.time()-t,1),"peak",peak())
