import mujoco,numpy as np,json
p='/home/user/mesozoic-labs/proportions/examples/stegosaurus_stenops/model.xml'
m=mujoco.MjModel.from_xml_path(p); d=mujoco.MjData(m); mujoco.mj_forward(m,d); X=.62; out={}
def geomV(i):
    k=m.geom_dataid[i]; a,n=m.mesh_vertadr[k],m.mesh_vertnum[k]; return m.mesh_vert[a:a+n]@d.geom_xmat[i].reshape(3,3).T+d.geom_xpos[i]
def skinV(name):
    i=[q for q in range(m.nskin) if m.skin(q).name==name][0]; a,n=m.skin_vertadr[i],m.skin_vertnum[i]; return m.skin_vert[a:a+n].copy()
A=skinV('axial_hide'); print('axial skin x',A[:,0].min()+X,A[:,0].max()+X,'z',A[:,2].min(),A[:,2].max(),'half width',np.abs(A[:,1]).max())
beak=np.concatenate([geomV(i) for i in range(m.ngeom) if m.geom(i).name in('upper_beak','dentary')]); print('beak tip x %.3f'%(beak[:,0].max()+X),'lowest beak z %.3f'%beak[:,2].min())
xs=np.unique(A[:,0].round(4)); prof=[]
for x in xs:
    q=A[np.abs(A[:,0]-x)<1e-3]; prof.append((x+X,q[:,2].max(),q[:,2].min(),np.abs(q[:,1]).max(),q[np.argmax(np.abs(q[:,1])),2]))
prof=np.array(prof); out['profile']=prof.tolist(); print('total length %.3f'%(beak[:,0].max()-A[:,0].min()))
pl=[]
for i in range(m.ngeom):
    n=m.geom(i).name
    if n.startswith('plate_'):
        V=geomV(i); c=V.mean(0); u,s,vt=np.linalg.svd(V-c,full_matrices=False); th=np.ptp((V-c)@vt[2]); nr=vt[2]; side='L' if np.abs(V[:,1]).argmax()>=0 and V[np.abs(V[:,1]).argmax(),1]>0 else 'R'
        top=V[np.argmax(V[:,2])]; lean=np.degrees(np.arcsin(min(1,abs(nr[2])))); skin=np.interp(V[:,0].mean()+X,prof[:,0],prof[:,1]); 
        # exposed length and height above the skin line
        ex=V[V[:,2]>np.interp(V[:,0]+X,prof[:,0],prof[:,1])]
        pl.append((n,side,c[0]+X,V[:,0].min()+X,V[:,0].max()+X,V[:,2].min(),V[:,2].max(),np.ptp(V[:,0]),th,lean,top[2]-skin,np.ptp(ex[:,0]) if len(ex) else 0, top[0]+X))
pl.sort(); out['plates']=[tuple(float(v) if not isinstance(v,str) else v for v in q) for q in pl]
for q in pl: print(q[0],q[1],'mid x %.3f (%.3f..%.3f) z %.3f..%.3f length %.3f thick %.3f lean %.1f above skin %.3f exposed length %.3f apex x %.3f'%q[2:])
for i in range(m.ngeom):
    n=m.geom(i).name
    if n.startswith('caudal'):
        V=geomV(i); c=V.mean(0); u,s,vt=np.linalg.svd(V-c,full_matrices=False); t=(V-c)@vt[0]; a,b=V[np.argmin(t)],V[np.argmax(t)]; 
        if abs(a[1])>abs(b[1]): a,b=b,a
        dr=(b-a)/np.linalg.norm(b-a); print(n,'base',(a+[X,0,0]).round(3),'tip',(b+[X,0,0]).round(3),'length %.3f'%np.linalg.norm(b-a),'dir',dr.round(3),'rise %.0f out %.0f'%(np.degrees(np.arcsin(dr[2])),np.degrees(np.arctan2(abs(dr[1]),-dr[0])))); out[n]=[float(np.linalg.norm(b-a)),float(a[0]+X),float(b[2])]
for leg in ('lf','lh'):
    S=skinV(leg+'_hide'); lo=S[S[:,2]<.03]; print(leg,'skin x %.3f..%.3f y %.3f..%.3f'%(S[:,0].min()+X,S[:,0].max()+X,S[:,1].min(),S[:,1].max()),'sole (z<30 mm) x %.3f..%.3f = %.3f, y %.3f..%.3f = %.3f'%(lo[:,0].min()+X,lo[:,0].max()+X,np.ptp(lo[:,0]),lo[:,1].min(),lo[:,1].max(),np.ptp(lo[:,1])))
    J=[d.xpos[m.body(leg+'_'+q).id] for q in('upper','lower','foot')]; g=lambda a,b,c: np.degrees(np.arccos((a-b)@(c-b)/np.linalg.norm(a-b)/np.linalg.norm(c-b))); print('   spacing',np.linalg.norm(J[0]-J[1]).round(4),np.linalg.norm(J[1]-J[2]).round(4),'inside angle %.1f'%g(*J),'upper bone slope %.1f lower %.1f deg from vertical'%(np.degrees(np.arctan2(J[1][0]-J[0][0],J[0][2]-J[1][2])),np.degrees(np.arctan2(J[2][0]-J[1][0],J[1][2]-J[2][2]))))
    for z in (1.2,1.0,.8,.6,.4,.25,.1):
        q=S[np.abs(S[:,2]-z)<.035]; 
        if len(q): print('    z %.2f x %.3f..%.3f y %.3f..%.3f'%(z,q[:,0].min()+X,q[:,0].max()+X,q[:,1].min(),q[:,1].max()))
c=d.subtree_com[0]; print('com x %.3f z %.3f'%(c[0]+X,c[2]))
g={}
for i in range(m.nbody):
    n=m.body(i).name; k='tail' if n.startswith('tail') else 'neck+head' if n=='neck' else 'trunk' if n=='torso' else n[1:]; g[k]=g.get(k,0)+m.body_mass[i]
print({k:round(float(v),1) for k,v in g.items()})
for n in ('axial_collision_skull','axial_collision_neck','trunk_armour_inertia','axial_collision_pelvis','axial_collision_ribs','axial_collision_chest'): 
    print(n,'mass n/a in compiled model; geom size',m.geom(n).size.round(3))
o=[m.geom(i).name for i in range(m.ngeom) if 'orbit' in m.geom(i).name]; print('eye',(d.geom_xpos[m.geom('l_orbit').id]+[X,0,0]).round(3),m.geom('l_orbit').size.round(4),'iris',m.geom('l_iris').size.round(4))
json.dump(out,open('/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_check/model_measured.json','w'))
