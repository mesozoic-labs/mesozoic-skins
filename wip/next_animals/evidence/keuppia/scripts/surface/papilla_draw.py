import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from papilla_lines import *
from PIL import Image, ImageDraw
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
im=Image.open(b+'work_surface/allen/c11G.png').convert('RGB').crop((0,0,700,470)); d=ImageDraw.Draw(im); d.line(DOME,fill=(0,220,0),width=3)
im2=Image.open(b+'work_surface/allen/c9a.png').convert('RGB').crop((290,60,1650,945)); d=ImageDraw.Draw(im2); d.line([(x-290,y-60) for x,y in SPIKE],fill=(0,220,0),width=4)
o=Image.new('RGB',(1360,470*2-60+885+10),'white'); o.paste(im.resize((1260,846)),(0,0)); o.paste(im2,(0,860)); o=o.crop((0,0,1360,860+885)); o.save(b+'figures/surface/skin_papilla_sections_allen2014_fig9G_fig7A_traced.png'); print(o.size)
