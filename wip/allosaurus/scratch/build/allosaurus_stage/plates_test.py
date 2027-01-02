"""Plates of dry mud by nodes, on a plain square that gets wetter to one side."""
import sys, time
import bpy, numpy as np
from sculptkit import studio
out=sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=studio.cycles((1000,600),16)
mat=bpy.data.materials.new("m"); nt=mat.node_tree; N,L=nt.nodes,nt.links; sh=N["Principled BSDF"]
sh.inputs["Base Color"].default_value=(0.307,0.233,0.145,1); sh.inputs["Roughness"].default_value=0.9
m=studio.math(mat)
def node(kind,_set={},**inputs):
    n=N.new("ShaderNode"+kind)
    for k,v in _set.items(): setattr(n,k,v)
    for k,v in inputs.items():
        sock=n.inputs[k.replace("_"," ")]
        if isinstance(v,bpy.types.NodeSocket): L.new(v,sock)
        else: sock.default_value=v
    return n.outputs
def vec(op,*v):
    n=N.new("ShaderNodeVectorMath"); n.operation=op
    for sock,val in zip(n.inputs,v):
        if isinstance(val,bpy.types.NodeSocket): L.new(val,sock)
        elif val is not None: sock.default_value=val
    return n.outputs["Value"] if op in ("DOT_PRODUCT","LENGTH","DISTANCE") else n.outputs["Vector"]
def smooth(x,a,b):
    n=N.new("ShaderNodeMapRange"); n.interpolation_type="SMOOTHSTEP"
    for k,v in (("Value",x),("From Min",a),("From Max",b)):
        if isinstance(v,bpy.types.NodeSocket): L.new(v,n.inputs[k])
        else: n.inputs[k].default_value=v
    return n.outputs[0]
p0=node("TexCoord")["Object"]
p=vec("MULTIPLY",p0,(1,1,0))
n1=node("TexNoise",Vector=p,Scale=1/0.20,Detail=3.0)["Color"]
n2=node("TexNoise",Vector=p,Scale=1/0.035,Detail=2.0)["Color"]
q=vec("MULTIPLY_ADD",vec("SUBTRACT",n1,(.5,.5,.5)),(0.060,0.060,0),p)
q=vec("MULTIPLY_ADD",vec("SUBTRACT",n2,(.5,.5,.5)),(0.008,0.008,0),q)
def cells(feature,where,size,rand=0.9): 
    return node("TexVoronoi",{"feature":feature,"voronoi_dimensions":"2D"},Vector=where,Scale=1/size,Randomness=rand)
one,two=cells("F1",q,0.135),cells("F2",q,0.135)
a,b=vec("MULTIPLY",one["Position"],(1,1,0)),vec("MULTIPLY",two["Position"],(1,1,0))
apart=vec("SUBTRACT",b,a)
inside=vec("DOT_PRODUCT",vec("SUBTRACT",vec("SCALE",vec("ADD",a,b)),q),vec("NORMALIZE",apart))
# scale node
sc=[n for n in N if n.type=="VECT_MATH" and n.operation=="SCALE"][0]; sc.inputs["Scale"].default_value=0.5
pieces=[cells("F1",w,0.45,1.0)["Color"] for w in (a,b)]
wide=m("GREATER_THAN",vec("DISTANCE",*pieces),0.001)
rnd=node("TexWhiteNoise",{"noise_dimensions":"2D"},Vector=vec("ADD",a,b))["Value"]
half=m("MULTIPLY",m("MULTIPLY_ADD",wide,0.0055,0.0030),m("MULTIPLY_ADD",rnd,0.9,0.55))
ins=m("SUBTRACT",inside,half)
own=N.new("ShaderNodeSeparateColor"); L.new(one["Color"],own.inputs[0])
lean=vec("MULTIPLY_ADD",one["Color"],(0.09,0.09,0),(-0.045,-0.045,0))
# lean uses r,g ; curl uses blue
tilt=vec("DOT_PRODUCT",vec("SUBTRACT",q,a),lean)
curl=m("MULTIPLY",m("MULTIPLY_ADD",own.outputs[2],0.009,0.003),m("EXPONENT",m("MULTIPLY",m("MAXIMUM",ins,0.0),-1/0.018)))
fine=m("MULTIPLY",m("SUBTRACT",node("TexNoise",Vector=p,Scale=1/0.05,Detail=5.0)["Fac"],0.5),0.004)
top=m("ADD",m("ADD",tilt,curl),fine)
h=m("ADD",m("MULTIPLY",m("SUBTRACT",top,-0.034),smooth(ins,-0.0030,0.0016)),-0.034)
d=N.new("ShaderNodeDisplacement"); d.inputs["Scale"].default_value=1.0; d.inputs["Midlevel"].default_value=0.0
L.new(h,d.inputs["Height"]); L.new(d.outputs[0],N["Material Output"].inputs["Displacement"])
mat.displacement_method="DISPLACEMENT"
v=3*np.array([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)])
me=studio.shape("g",v,[(0,1,2,3)],mat); o=studio.put(me,(0,0,0))
f=o.modifiers.new("fine","SUBSURF"); f.subdivision_type="SIMPLE"; f.use_adaptive_subdivision=True; f.adaptive_pixel_size=1.0; f.use_pin_to_last=True
studio.daylight(25,80,5.0,0.07,(1.0,0.77,0.55),0.7,0.8)
files=[]
for name,view in {"top":((0,0,0),4,50,50,50),"low":((0,0,0),4.5,50,14,50),"near":((0,0,0),1.3,40,35,50)}.items():
    t=time.time(); studio.camera(name,*view); studio.shoot(f"{out}_{name}.png"); print(name,round(time.time()-t,1)); files.append(f"{out}_{name}.png")
import subprocess
subprocess.run([sys.executable,"sheet.py",out+".png","2",*files])
