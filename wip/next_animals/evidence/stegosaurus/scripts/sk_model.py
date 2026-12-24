import mujoco,numpy as np
m=mujoco.MjModel.from_xml_path('/home/user/mesozoic-labs/proportions/examples/stegosaurus_stenops/model.xml'); d=mujoco.MjData(m)
if m.nkey: mujoco.mj_resetDataKeyframe(m,d,0)
mujoco.mj_forward(m,d); n=lambda t,i:mujoco.mj_id2name(m,t,i)
print('mass',m.body_mass.sum(),'nbody',m.nbody,'njnt',m.njnt,'nkey',m.nkey,'nsite',m.nsite,'ngeom',m.ngeom)
for i in range(1,m.nbody): 
    a=m.body_jntadr[i]; k=m.body_jntnum[i]
    print('%-22s pos %s mass %.2f'%(n(mujoco.mjtObj.mjOBJ_BODY,i),np.round(d.xpos[i]+[.62,0,0],3),m.body_mass[i]),' '.join('%s@%s'%(n(mujoco.mjtObj.mjOBJ_JOINT,j),np.round(d.xanchor[j]+[.62,0,0],3).tolist()) for j in range(a,a+k)) if k else '')
for i in range(m.nsite): print('site %-20s %s'%(n(mujoco.mjtObj.mjOBJ_SITE,i),np.round(d.site_xpos[i]+[.62,0,0],3)))
