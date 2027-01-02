import sys,time,resource,bpy,numpy as np
from sculptkit import studio
import stage
bpy.ops.wm.read_factory_settings(use_empty=True)
s=studio.cycles((640,360),1); s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False
bed=stage.ground(); stage.light(); studio.camera("c",(0,0,0),12,60,40,50)
bed.modifiers["relief"].show_render=False
def shot(label):
    r=[]
    for n in (1,13):
        s.cycles.samples=n; t=time.time(); studio.shoot("pics/dice.png"); r.append(time.time()-t)
    print(label,round(r[0],1),round(r[1],1),"us thread time per pixel sample",round((r[1]-r[0])/12/640/360*2e6,2), flush=True)
shot("warm"); shot("both")
m=bed.data.materials[0]; nt=m.node_tree
m.displacement_method="DISPLACEMENT"; shot("no bump")
pb=nt.nodes["Principled BSDF"]
def cut(name,val):
    sock=pb.inputs[name]
    for l in list(sock.links): nt.links.remove(l)
    sock.default_value=val
cut("Roughness",0.9); cut("Specular IOR Level",0.1); shot("no rough/gloss")
cut("Base Color",(0.3,0.25,0.15,1)); shot("no color")
out=nt.nodes["Material Output"]; d=nt.nodes.new("ShaderNodeBsdfDiffuse"); nt.links.new(d.outputs[0],out.inputs["Surface"]); shot("diffuse alone")
s.cycles.max_bounces=0; shot("no bounces")
bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value=0; shot("no sky light")
