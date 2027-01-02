import sys,time,resource,bpy,numpy as np
from sculptkit import studio
import stage
bpy.ops.wm.read_factory_settings(use_empty=True)
s=studio.cycles((640,360),1)
s.cycles.use_denoising=False
bed=stage.ground(); stage.light(); studio.camera("c",*stage.CAMERAS["camera_whole"])
def shot(label):
    t=time.time(); studio.shoot("pics/dice.png"); print(label,round(time.time()-t,1),"peak",round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2),flush=True)
m=bed.modifiers["relief"]
shot("warm")
for px,off,size in ((1000,20,(640,360)),(8,20,(640,360)),(2.5,20,(640,360)),(2.5,100,(640,360)),(2.5,20,(1920,1080)),(1.5,20,(1920,1080))):
    m.adaptive_pixel_size=px; s.cycles.offscreen_dicing_scale=off; s.render.resolution_x,s.render.resolution_y=size
    shot((px,off,size))
