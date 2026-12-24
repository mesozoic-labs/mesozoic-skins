import mujoco,numpy as np
p='/home/user/mesozoic-labs/proportions/examples/stegosaurus_stenops/model.xml'
m=mujoco.MjModel.from_xml_path(p); d=mujoco.MjData(m); mujoco.mj_forward(m,d)
print('nbody',m.nbody,'njnt',m.njnt,'ngeom',m.ngeom,'nkey',m.nkey,'nskin',m.nskin,'total mass %.2f'%m.body_mass.sum())
for i in range(m.nbody): print(m.body(i).name,'pos',d.xpos[i].round(3),'mass %.2f'%m.body_mass[i],'com',d.xipos[i].round(3))
for j in range(m.njnt): print(m.joint(j).name,m.jnt_type[j],'range deg',np.degrees(m.jnt_range[j]).round(1),'axis',m.jnt_axis[j].round(2),'anchor',d.xanchor[j].round(3))
print('com',d.subtree_com[0].round(3))
print([m.geom(i).name for i in range(m.ngeom)])
