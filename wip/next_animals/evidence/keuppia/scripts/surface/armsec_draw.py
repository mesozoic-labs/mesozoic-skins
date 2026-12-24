import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from armsec_lines import *
from PIL import Image, ImageDraw
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
im=Image.open(b+'work_surface/arms/ols1a_x4.png').convert('RGB'); d=ImageDraw.Draw(im)
for L,c in [(SKIN,(200,0,160)),(RIM_R,(0,0,0)),(LUMEN,(0,40,255)),(RIM_L,(0,0,0)),(SKIN2,(200,0,160)),(CORE,(0,150,0)),(CAV,(255,80,0)),(ACET_OUT,(0,150,150)),(INF_OUT_L,(0,150,150)),(INF_OUT_R,(0,150,150))]:
    d.line(L,fill=c,width=5)
im.save(b+'figures/surface/arm_section_octopus_bimaculoides_olson2025_fig1a_traced.png')
