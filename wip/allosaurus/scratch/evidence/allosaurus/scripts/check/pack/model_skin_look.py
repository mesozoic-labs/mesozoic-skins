"""Checks and pictures of the trial model (work_check/model_try): the visible-foot test of the project, sizes of the skin, and views from the renderer."""
import os,sys; os.environ.setdefault('MUJOCO_GL','egl')
import numpy as np,mujoco
F='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'; m=mujoco.MjModel.from_xml_path(F+'work_check/model_try/new/allosaurus_fragilis_anatomical.xml'); d=mujoco.MjData(m); mujoco.mj_resetDataKeyframe(m,d,0); mujoco.mj_forward(m,d)
sc=mujoco.MjvScene(m,maxgeom=m.ngeom+100); op=mujoco.MjvOption(); op.skingroup[:]=1; mujoco.mjv_updateScene(m,d,op,None,mujoco.MjvCamera(),mujoco.mjtCatBit.mjCAT_ALL,sc)
V=sc.skinvert.reshape(-1,3); lo=np.minimum.reduceat(V[:,2],m.skin_vertadr)
for n in('l_hallux_claw','l_digit_2','l_digit_3','l_digit_4','l_ungual_2','l_ungual_3','l_ungual_4'): print(n,'lowest point mm',round(1000*float(lo[m.skin(n).id]),1))
g=m.geom('l_plantar_hide'); print('sole',round(1000*float(d.geom_xpos[g.id,2]-g.size[2]),2),'mm'); a=m.skin('axial_hide').id; A=V[m.skin_vertadr[a]:m.skin_vertadr[a]+m.skin_vertnum[a]]; print('body skin x',A[:,0].min().round(3),A[:,0].max().round(3),'highest',A[A[:,2].argmax()].round(3),'width',(A[:,1].max()*2).round(3)); h=A[(A[:,0]>2.40)&(A[:,0]<2.47)]; print('crest top',h[h[:,2].argmax()].round(3))
try:
    r=mujoco.Renderer(m,760,1280); c=mujoco.MjvCamera(); op=mujoco.MjvOption(); op.geomgroup[:]=0; op.geomgroup[0]=1; op.geomgroup[1]=1; op.skingroup[:]=1; op.sitegroup[:]=0
    from PIL import Image
    for n,look,dist,az,el in(('side',(-.9,0,1.2),8.2,90,-4),('head',(2.5,0,2.02),1.9,115,-8),('foot',(.1,.2,.15),1.35,130,-18),('arm',(1.2,.1,1.1),1.9,110,-6)):
        c.lookat[:]=look; c.distance=dist; c.azimuth=az; c.elevation=el; r.update_scene(d,c,op); Image.fromarray(r.render()).save(F+'work_check/model_try/view_%s.png'%n)
    print('rendered')
except Exception as e: print('no renderer:',type(e).__name__,str(e)[:200])
