"""crop_test.py OUT px offscreen compact view x0 x1 y0 y1 samples: part of the 1920x1080 picture."""
import sys,time,resource,bpy,numpy as np
from sculptkit import studio
import stage, animal_in
out,px,off,compact,view=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
x0,x1,y0,y1=map(float,sys.argv[6:10]); n=int(sys.argv[10])
bpy.ops.wm.read_factory_settings(use_empty=True)
s=studio.cycles((1920,1080),n)
if "bare" not in sys.argv: animal_in.clay()
bed=stage.ground(); stage.light(); studio.camera("c",*stage.CAMERAS[view])
bed.modifiers["relief"].adaptive_pixel_size=px; s.cycles.offscreen_dicing_scale=off; s.cycles.debug_use_compact_bvh=bool(compact)
s.cycles.use_adaptive_sampling,s.cycles.adaptive_threshold=True,0.02
s.render.use_border=s.render.use_crop_to_border=True
s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=x0,x1,y0,y1
t=time.time(); studio.shoot(out); print(sys.argv[2:],round(time.time()-t,1),"s peak",round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2),flush=True)
