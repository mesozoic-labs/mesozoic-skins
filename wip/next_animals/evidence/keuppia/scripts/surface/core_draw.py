import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from core_lines import *
from PIL import Image, ImageDraw
import numpy as np
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
im=Image.open(b+'work_surface/arms/ww2_top.png').convert('RGB').crop((0,0,960,1000)); d=ImageDraw.Draw(im)
for L,c in [(CORE,(0,255,0)),(CAV,(255,140,0)),(CORD,(0,200,255))]: d.line(L,fill=c,width=3)
im.save(b+'figures/surface/arm_core_abdopus_aculeatus_west_wardill2025_fig2A_traced.png')
def area(L):
    p=np.array(L,float); x,y=p[:,0],p[:,1]; return 0.5*abs((x[:-1]*y[1:]-x[1:]*y[:-1]).sum())
for n,L in [('core',CORE),('cav',CAV),('cord',CORD)]:
    p=np.array(L)/PXC; print(n,'w %.2f h %.2f mm area %.2f mm2'%(np.ptp(p[:,0]),np.ptp(p[:,1]),area(L)/PXC**2))
a=np.asarray(Image.open(b+'work_surface/arms/ww2_top.png').convert('L')).astype(int)
r=a[922,560:925]; k=np.where(r>200)[0]+560; print('bar',k.min(),k.max(),k.max()-k.min()+1)
