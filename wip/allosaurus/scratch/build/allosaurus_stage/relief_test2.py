"""Several ripple settings side by side from above, low sun."""
import sys, time
import bpy, numpy as np
from sculptkit import studio
out=sys.argv[1]
sets=eval(sys.argv[2])   # list of (scale, freq per m, anis, warp, crest, power)
files=[]
for k,(scale,freq,anis,warp,crest,power,high) in enumerate(sets):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=studio.cycles((800,500),16)
    mat=bpy.data.materials.new("m"); nt=mat.node_tree; N,L=nt.nodes,nt.links; sh=N["Principled BSDF"]
    sh.inputs["Base Color"].default_value=(0.5,0.39,0.23,1); sh.inputs["Roughness"].default_value=0.95
    m=studio.math(mat)
    tc=N.new("ShaderNodeTexCoord").outputs["Object"]
    wn=N.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value=1/0.45; wn.inputs["Detail"].default_value=2; L.new(tc,wn.inputs["Vector"])
    va=N.new("ShaderNodeVectorMath"); va.operation="MULTIPLY_ADD"; L.new(wn.outputs["Color"],va.inputs[0]); va.inputs[1].default_value=(warp,warp,0); L.new(tc,va.inputs[2])
    g=N.new("ShaderNodeTexGabor"); g.gabor_type="2D"
    L.new(va.outputs[0],g.inputs["Vector"])
    g.inputs["Scale"].default_value=scale; g.inputs["Frequency"].default_value=freq/scale; g.inputs["Anisotropy"].default_value=anis
    [i for i in g.inputs if i.name=="Orientation"][0].default_value=np.deg2rad(25)
    ph=g.outputs["Phase"]
    up=m("DIVIDE",ph,crest); down=m("DIVIDE",m("SUBTRACT",1.0,ph),1-crest)
    saw=m("POWER",m("MINIMUM",up,down),power)
    h=m("MULTIPLY",saw,high)
    h=m("MULTIPLY",h,m("MINIMUM",m("MULTIPLY",g.outputs["Intensity"],2.5),1.0))
    d=N.new("ShaderNodeDisplacement"); d.inputs["Scale"].default_value=1.0; d.inputs["Midlevel"].default_value=0.0
    L.new(h,d.inputs["Height"]); L.new(d.outputs[0],N["Material Output"].inputs["Displacement"])
    mat.displacement_method="DISPLACEMENT"
    v=3*np.array([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)])
    me=studio.shape("g",v,[(0,1,2,3)],mat); o=studio.put(me,(0,0,0))
    f=o.modifiers.new("fine","SUBSURF"); f.subdivision_type="SIMPLE"; f.use_adaptive_subdivision=True; f.adaptive_pixel_size=1.5; f.use_pin_to_last=True
    studio.daylight(25,80,5.0,0.07,(1.0,0.77,0.55),0.7,0.8)
    t=time.time()
    studio.camera("a",(0,0,0),5,50,38,50); studio.shoot(f"{out}_{k}.png"); print(k,round(time.time()-t,1)); files.append(f"{out}_{k}.png")
import subprocess
subprocess.run([sys.executable,"sheet.py",out+".png","2",*files])
