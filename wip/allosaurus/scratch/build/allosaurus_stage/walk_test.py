"""walk_test.py OUT.png [WAY ...] [--view ...]: the prints of the engineer's walk in the ground, by tracks.tread()."""
import sys,time,resource,bpy,mujoco,numpy as np
from sculptkit import rig, studio, tracks
import stage
W="/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/build/final"
out=sys.argv[1]; ways=[float(k) for k in sys.argv[2:]]
model=rig.load(f"{W}/adult.xml"); data=mujoco.MjData(model)
names=[model.body(i).name for i in range(1,model.nbody)]; place,turn=[],[]
for q in np.load(f"{W}/walk.npz")["qpos"]:
    data.qpos[:]=q; mujoco.mj_kinematics(model,data); place.append(data.xpos[1:].copy()); turn.append(data.xquat[1:].copy())
data.qpos[:]=model.qpos0; mujoco.mj_kinematics(model,data)
meta={"bodies":names,"parents":[int(model.body_parentid[i])-1 for i in range(1,model.nbody)]}
table={"motion_pos":np.array(place),"motion_quat":np.array(turn),"body_pos":data.xpos[1:].copy()}
steps=tracks.landings(meta,table,tuple(stage.SOLES)); print([(s.foot[:5],round(float(s.way),2),s.shift.round(2).tolist()) for s in steps])
bpy.ops.wm.read_factory_settings(use_empty=True)
s=studio.cycles((800,450),10); s.cycles.use_adaptive_sampling,s.cycles.adaptive_threshold=True,0.03
t=time.time(); bed=stage.ground(); arm=bpy.data.objects.new("rig",None); s.collection.objects.link(arm)
tracks.tread(bed,arm,meta,table,tuple(stage.SOLES),stage.PRINTS.press,stage.walked); print("trodden",round(time.time()-t,1),[m.name for m in bed.modifiers])
stage.light(); ims=[]
for k,w in enumerate(ways):
    arm["way"]=w; arm.update_tag(); bpy.context.view_layer.update()
    if w>0: studio.camera(f"c{k}",(w+0.3,0,0),5.2,70,24,40)
    else: studio.camera(f"c{k}",(0,0,0),5.2,70,24,40)
    studio.shoot(f"{out}.{k}.png"); ims.append(f"{out}.{k}.png"); print(w,round(time.time()-t,1),flush=True)
from PIL import Image
ims and studio.page([[Image.open(i).convert("RGB")] for i in ims]).save(out)
bpy.ops.wm.save_as_mainfile(filepath=out.replace(".png",".blend"),compress=True)
import os; print(os.path.getsize(out.replace(".png",".blend"))/1e6,"MB peak",round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2))
