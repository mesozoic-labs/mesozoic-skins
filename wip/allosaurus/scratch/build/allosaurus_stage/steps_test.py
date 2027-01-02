"""steps_test.py DIR MODEL: where the feet of a recorded walk come down, without Blender's renders."""
import sys, mujoco, numpy as np
from sculptkit import rig, tracks
import stage
W,M=sys.argv[1:3]
z=np.load(f"{W}/walk.npz"); print({k:z[k].shape for k in z.files})
model=rig.load(f"{W}/{M}"); data=mujoco.MjData(model); names=[model.body(i).name for i in range(1,model.nbody)]
if "qpos" in z.files:
    place,turn=[],[]
    for q in z["qpos"]:
        data.qpos[:]=q; mujoco.mj_kinematics(model,data); place.append(data.xpos[1:].copy()); turn.append(data.xquat[1:].copy())
    place,turn=np.array(place),np.array(turn)
else: place,turn=z["motion_pos"],z["motion_quat"]
data.qpos[:]=model.qpos0; mujoco.mj_kinematics(model,data)
meta={"bodies":names,"parents":[int(model.body_parentid[i])-1 for i in range(1,model.nbody)]}
table={"motion_pos":place,"motion_quat":turn,"body_pos":data.xpos[1:].copy()}
print("root",names[meta["parents"].index(-1)],data.xpos[1].round(3),"way",place[:,0,0].min().round(2),place[:,0,0].max().round(2))
for s in tracks.landings(meta,table,tuple(stage.SOLES)): print(s.foot,round(float(s.way),2),"shift",s.shift.round(3).tolist(),"turn",round(float(np.degrees(s.turn)),1),"print middle",(stage.SOLES[s.foot][:,:2].mean(0)+s.shift).round(2).tolist())
for f in stage.SOLES: print(f,"bone at rest",table["body_pos"][names.index(f)].round(3), "soles middle",stage.SOLES[f][:,:2].mean(0).round(3))
