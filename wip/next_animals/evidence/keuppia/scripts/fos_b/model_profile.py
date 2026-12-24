"""Width and height profile of the main project's skin (body only), written to work_fossils/model/profile.json."""
import mujoco,numpy as np,json
P='/home/user/mesozoic-labs/proportions/examples/keuppia_levante/model.xml'
m=mujoco.MjModel.from_xml_path(P); S=mujoco.mjtObj.mjOBJ_SKIN; out={}
for i in range(m.nskin):
    a,n=m.skin_vertadr[i],m.skin_vertnum[i]; v=m.skin_vert[a:a+n].astype(float)*1000; fa,fn=m.skin_faceadr[i],m.skin_facenum[i]; f=m.skin_face[fa:fa+fn]; name=mujoco.mj_id2name(m,S,i)
    if name!='mantle_head_and_crown_mantle': continue
    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); p,q=v[e[:,0]],v[e[:,1]]; rows=[]
    for x in list(np.arange(-113.5,-100,1.5))+list(range(-99,11,3)):
        k=(p[:,0]-x)*(q[:,0]-x)<=0; k&=abs(p[:,0]-q[:,0])>1e-9; t=(x-p[k,0])/(q[k,0]-p[k,0]); c=p[k]+t[:,None]*(q[k]-p[k])
        if len(c): rows.append([round(float(x),1)]+[round(float(w),1) for w in (c[:,1].min(),c[:,1].max(),c[:,2].min(),c[:,2].max())])
    out=rows
json.dump(out,open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_fossils/model/profile.json','w'))
for r in out: print(r,'width',round(r[2]-r[1],1),'height',round(r[4]-r[3],1))
