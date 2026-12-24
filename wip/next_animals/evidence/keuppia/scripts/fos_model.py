"""Load the main project's Keuppia model (read only) and measure it."""
import mujoco, numpy as np, collections, os
P='/home/user/mesozoic-labs/proportions/examples/keuppia_levante/model.xml'
m=mujoco.MjModel.from_xml_path(P); d=mujoco.MjData(m); mujoco.mj_forward(m,d)
N=lambda t,i: mujoco.mj_id2name(m,t,i)
print('nbody',m.nbody,'ngeom',m.ngeom,'nmesh',m.nmesh,'njnt',m.njnt,'mass',m.body_subtreemass[0],m.body_mass.sum(),'gravity',m.opt.gravity,'density',m.opt.density,'visc',m.opt.viscosity)
print('density of geoms? masses:')
G=mujoco.mjtObj.mjOBJ_GEOM; B=mujoco.mjtObj.mjOBJ_BODY
c=collections.OrderedDict()
for g in range(m.ngeom):
    n=N(G,g) or ''; b=N(B,m.geom_bodyid[g]); c.setdefault(b,[]).append((n,m.geom_type[g],np.round(m.geom_size[g]*1000,2).tolist(),np.round(d.geom_xpos[g]*1000,1).tolist(),m.geom_group[g],int(m.geom_contype[g])))
for b,v in list(c.items())[:3]:
    print('BODY',b,round(m.body_mass[mujoco.mj_name2id(m,B,b)]*1000,2),'g');
    for x in v[:60]: print('   ',x)
print(list(c.keys())[:40])
for i in range(m.nmesh):
    a,n=m.mesh_vertadr[i],m.mesh_vertnum[i]; v=m.mesh_vert[a:a+n]*1000; print('mesh',N(mujoco.mjtObj.mjOBJ_MESH,i),n,'faces',m.mesh_facenum[i],'min',np.round(v.min(0),1),'max',np.round(v.max(0),1))
print('nskin',m.nskin, [m.skin_vertnum[i] for i in range(m.nskin)])
for i in range(m.nskin):
    a,n=m.skin_vertadr[i],m.skin_vertnum[i]; v=m.skin_vert[a:a+n]*1000; print('skin',N(mujoco.mjtObj.mjOBJ_SKIN,i),n,np.round(v.min(0),1),np.round(v.max(0),1))
rows=[]
for k in range(8):
    pts=[]; L=0
    for j in range(10):
        b=mujoco.mj_name2id(m,B,f'arm{k}_{j}'); g=m.body_geomadr[b]; r,h=m.geom_size[g][:2]*1000; L+=2*h if j else 2*h
        ax=d.geom_xmat[g].reshape(3,3)[:,2]; c0=d.geom_xpos[g]*1000; pts.append((np.round(c0-ax*h,1).tolist(),np.round(c0+ax*h,1).tolist(),round(r,2),round(2*h,1)))
    print('arm',k,'root',np.round(d.xpos[mujoco.mj_name2id(m,B,f'arm{k}_0')]*1000,1),'length',round(L,1),'radii',[p[2] for p in pts],'link len',[p[3] for p in pts][:3],'tip',pts[-1][1])
print('names of joints',[N(mujoco.mjtObj.mjOBJ_JOINT,i) for i in range(4)],'range',m.jnt_range[:4])
print('all geoms total',[ (N(G,i)) for i in range(m.ngeom)][:6],'bodies w mass',[(N(B,i),round(m.body_mass[i]*1000,2)) for i in range(m.nbody)][:14])
