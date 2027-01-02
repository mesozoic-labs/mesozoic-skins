"""What the groups of nodes cost for each sample: a plane that fills the picture shows their output as light."""
import sys,time,bpy,numpy as np
from sculptkit import studio
import stage
bpy.ops.wm.read_factory_settings(use_empty=True)
s=studio.cycles((640,360),64); s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=0
q=10*np.array([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)])
def trial(name,build):
    m=bpy.data.materials.new(name); look=stage.Look(m); m.node_tree.nodes.remove(m.node_tree.nodes["Principled BSDF"])
    where=look.vector("MULTIPLY",look.node("TexCoord")["Object"],(1,1,0))
    e=look.node("Emission",{"Color":build(look,where)})[0]
    look.tree.links.new(e,look.tree.nodes["Material Output"].inputs["Surface"])
    o=studio.put(studio.shape(name,q,[(0,1,2,3)],m),(0,0,0))
    studio.camera("c",(0,0,0),5,90,89,50)
    t=time.time(); studio.shoot("pics/cost.png"); d=time.time()-t
    bpy.data.objects.remove(o); return d
base=trial("nothing",lambda l,w:w)
print("base",round(base,2))
n=640*360*64
for name,b in {
 "ripples":lambda l,w:stage.ripples(l,w,26,1/14,0.012),
 "plates":lambda l,w:stage.plates(l,w,1.0)[0],
 "pebbles":lambda l,w:stage.pebbles(l,w,0.07,0.5)[0],
 "noise d2":lambda l,w:l.noise(w,0.3,2.0), "noise d6":lambda l,w:l.noise(w,0.3,6.0),
 "voronoi":lambda l,w:l.node("TexVoronoi",{"Vector":w,"Scale":7.0},voronoi_dimensions="2D")["Color"],
 "voronoi F2":lambda l,w:l.node("TexVoronoi",{"Vector":w,"Scale":7.0},voronoi_dimensions="2D",feature="F2")["Color"],
 "gabor":lambda l,w:l.node("TexGabor",{"Vector":w,"Scale":2.5,"Frequency":5.0},gabor_type="2D")["Phase"],
}.items():
    d=trial(name,b); print(name, round(d,2), "ns per sample on one thread:", round((d-base)/n*2e9))
