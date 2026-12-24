import mujoco,numpy as np
m=mujoco.MjModel.from_xml_path('/home/user/mesozoic-labs/proportions/examples/stegosaurus_stenops/model.xml'); d=mujoco.MjData(m); mujoco.mj_forward(m,d); print('centre of mass, hip axes',np.round(d.subtree_com[0]+[.62,0,0],3),'mass',m.body_mass.sum())
lo=np.full(3,9.); hi=-lo
for g in range(m.ngeom):
    if m.geom_type[g]==mujoco.mjtGeom.mjGEOM_MESH:
        k=m.geom_dataid[g]; a,n=m.mesh_vertadr[k],m.mesh_vertnum[k]; v=m.mesh_vert[a:a+n]@d.geom_xmat[g].reshape(3,3).T+d.geom_xpos[g]; nm=mujoco.mj_id2name(m,mujoco.mjtObj.mjOBJ_GEOM,g); mm=mujoco.mj_id2name(m,mujoco.mjtObj.mjOBJ_MESH,k); print(nm,mm,np.round(v.min(0)+[.62,0,0],3),np.round(v.max(0)+[.62,0,0],3)) if n>50 else None
