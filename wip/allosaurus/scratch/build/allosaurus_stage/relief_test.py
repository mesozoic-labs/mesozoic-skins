"""Ripples and plates by nodes, on a plain square, seen from above and from low."""
import sys, time
import bpy, numpy as np
from sculptkit import studio
bpy.ops.wm.read_factory_settings(use_empty=True)
out=sys.argv[1]; what=sys.argv[2]
s=studio.cycles((900,560),24)
mat=bpy.data.materials.new("m"); nt=mat.node_tree; N,L=nt.nodes,nt.links; sh=N["Principled BSDF"]
sh.inputs["Base Color"].default_value=(0.5,0.39,0.23,1); sh.inputs["Roughness"].default_value=0.95
m=studio.math(mat)
tc=N.new("ShaderNodeTexCoord").outputs["Object"]
if what=="gabor":
    g=N.new("ShaderNodeTexGabor"); g.gabor_type="2D"
    L.new(tc,g.inputs["Vector"])
    g.inputs["Scale"].default_value=float(sys.argv[3]); g.inputs["Frequency"].default_value=float(sys.argv[4]); g.inputs["Anisotropy"].default_value=float(sys.argv[5])
    [i for i in g.inputs if i.name=="Orientation"][0].default_value=np.deg2rad(25)
    ph=g.outputs["Phase"]
    # asymmetric profile
    up=m("DIVIDE",ph,0.70); down=m("DIVIDE",m("SUBTRACT",1.0,ph),0.30)
    saw=m("POWER",m("MINIMUM",up,down),1.2)
    h=m("MULTIPLY",saw,0.011)
    h=m("MULTIPLY",h,m("MINIMUM",m("MULTIPLY",g.outputs["Intensity"],2.0),1.0))
d=N.new("ShaderNodeDisplacement"); d.inputs["Scale"].default_value=1.0; d.inputs["Midlevel"].default_value=0.0
L.new(h,d.inputs["Height"]); L.new(d.outputs[0],N["Material Output"].inputs["Displacement"])
mat.displacement_method="DISPLACEMENT"
v=3*np.array([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)])
me=studio.shape("g",v,[(0,1,2,3)],mat); o=studio.put(me,(0,0,0))
f=o.modifiers.new("fine","SUBSURF"); f.subdivision_type="SIMPLE"; f.use_adaptive_subdivision=True; f.adaptive_pixel_size=1.5; f.use_pin_to_last=True
studio.daylight(25,80,5.0,0.07,(1.0,0.77,0.55),0.7,0.8)
t=time.time()
studio.camera("a",(0,0,0),6,45,55,50); studio.shoot(out+"_top.png"); print("top",time.time()-t); t=time.time()
studio.camera("b",(0,0,0),5,50,12,50); studio.shoot(out+"_low.png"); print("low",time.time()-t)
