import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from suckerMR_lines import *
from PIL import Image, ImageDraw
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
im=Image.open(b+'work_surface/sucker/t13_4C_x3.png').convert('RGB'); d=ImageDraw.Draw(im)
for L,c in [(OUT_R,(255,0,200)),(FOOT_R,(0,0,0)),(LUMEN,(0,90,255)),(FOOT_L,(0,0,0)),(ACET_TOP,(0,200,0)),(NECK_OUT_L,(255,0,200))]: d.line(L,fill=c,width=4)
im.save(b+'figures/surface/sucker_section_attached_octopus_vulgaris_tramacere2013_fig4C_traced.png')
