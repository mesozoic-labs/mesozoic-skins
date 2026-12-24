import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from sucker2A_lines import *
from PIL import Image, ImageDraw
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
im=Image.open(b+'papers/tramacere2013/img/t13-001.png').convert('RGB').crop((8,8,485,566)); im=im.resize((im.width*3,im.height*3),Image.LANCZOS)
d=ImageDraw.Draw(im)
for L,c in [(LUMEN,(0,40,255)),(ACET,(0,140,0)),(INF_L,(0,140,0)),(INF_R,(0,140,0)),(SKIN_L,(120,0,160)),(RIM_L,(0,0,0))]:
    d.line(L,fill=c,width=3)
im.save(b+'figures/surface/sucker_section_octopus_vulgaris_tramacere2013_fig2A_traced.png'); print(im.size)
