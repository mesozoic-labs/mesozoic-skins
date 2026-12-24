"""Measure the skins (visible surface) of the main project's Keuppia model."""
import mujoco, numpy as np
P='/home/user/mesozoic-labs/proportions/examples/keuppia_levante/model.xml'
m=mujoco.MjModel.from_xml_path(P); d=mujoco.MjData(m); mujoco.mj_forward(m,d); S=mujoco.mjtObj.mjOBJ_SKIN
sk={}
for i in range(m.nskin):
    a,n=m.skin_vertadr[i],m.skin_vertnum[i]; v=m.skin_vert[a:a+n].astype(float)*1000; fa,fn=m.skin_faceadr[i],m.skin_facenum[i]; f=m.skin_face[fa:fa+fn]
    name=mujoco.mj_id2name(m,S,i); sk[name]=(v,f); print(name,n,fn,np.round(v.min(0),1),np.round(v.max(0),1))
v,f=sk['mantle_head_and_crown_mantle']
for x in (-114,-111,-103,-88,-67,-49,-34,-24,-16,-8,0,7):
    k=abs(v[:,0]-x)<0.6
    if k.any(): print(x,'y',np.round([v[k,1].min(),v[k,1].max()],1),'z',np.round([v[k,2].min(),v[k,2].max()],1))
a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; print('volume of the skin cm3',abs(np.einsum('ij,ij->i',a,np.cross(b,c)).sum())/6000)
