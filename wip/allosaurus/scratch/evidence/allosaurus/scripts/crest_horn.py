# where the bone of the brow crest of USNM 4734 is grooved (Gilmore 1920 Fig. 8 A, left lacrimal from outside) and where the horn cover is proposed
import json
from PIL import Image, ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
S=2.63  # px per mm: height 555 px = 211 mm (head part: scaled by the length of 194 mm of the same bone pair)
edge=[(385,222),(400,212),(420,203),(437,195),(447,191),(462,189),(478,187),(490,182),(500,185),(520,182),(550,180),(575,179),(600,181),(618,177),(640,175),(662,174),(680,171),(700,172),(714,177),(726,185),(735,200),(745,212),(752,228),(753,245),(750,270),(745,290),(740,310),(731,330),(718,345),(705,358),(690,372),(668,380),(650,387)]
strong=[(385,222),(400,228),(420,226),(440,218),(465,212),(500,212),(550,205),(600,206),(640,207),(665,214),(690,216),(712,214),(724,212)]
horn_low=[(385,222),(410,232),(440,232),(480,238),(520,246),(560,249),(600,250),(640,252),(675,256),(696,270),(700,300),(697,335),(680,352),(655,362),(640,372),(650,387)]
im=Image.open(B+'work_head/g20/fig8.png').convert('RGB'); k=2.5; x0,y0,x1,y1=215,150,780,520
v=im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS); d=ImageDraw.Draw(v); P=lambda p:[((x-x0)*k,(y-y0)*k) for x,y in p]
d.line(P(edge),fill=(220,0,0),width=3); d.line(P(strong),fill=(0,140,0),width=3); d.line(P(horn_low),fill=(0,90,230),width=3)
v.save(B+'figures/overlay_crest_horn_field_USNM4734_gilmore1920_fig8.png')
mm=lambda p:[[round((753-x)/S,1),round((171-y)/S,1)] for x,y in p]
json.dump(dict(edge=mm(edge),strong_grooves_lower_limit=mm(strong),horn_lower_border=mm(horn_low)),open(B+'work_surface/crest.json','w'))
import math
L=sum(math.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(edge[:23],edge[1:23]))/S; print('grooved top edge %.0f mm, all to the rear foot %.0f mm'%(L,sum(math.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(edge,edge[1:]))/S))
print('depth of strong grooves',[round((sy-min(ey for ex,ey in edge if abs(ex-sx)<14))/S,1) for sx,sy in strong[2:-2]])
print('top edge to the horn border',[round((sy-min([ey for ex,ey in edge[:21] if abs(ex-sx)<16] or [sy]))/S,1) for sx,sy in horn_low[1:9]])
