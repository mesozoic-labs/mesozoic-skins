import sys,time,resource,bpy,numpy as np
from sculptkit import studio
import stage
bpy.ops.wm.read_factory_settings(use_empty=True)
s=studio.cycles((640,360),1)
s.cycles.use_denoising=False
bed=stage.ground(); stage.light(); studio.camera("c",*stage.CAMERAS["camera_whole"])
def shot(label):
    t=time.time(); studio.shoot("pics/dice.png"); print(label,round(time.time()-t,1),flush=True)
shot("1 sample"); shot("1 sample again"); s.cycles.samples=5; shot("5 samples")
s.cycles.samples=1; bed.modifiers["relief"].show_render=False; shot("no relief, 1")
land=bpy.data.objects["land"]; land.hide_render=True; shot("no land, 1")
bed.hide_render=True; shot("no bed, 1"); bpy.data.objects["water"].hide_render=True; shot("only sky, 1")
