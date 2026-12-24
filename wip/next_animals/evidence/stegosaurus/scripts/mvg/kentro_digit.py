"""Digitise the standing posture of Kentrosaurus (Mallison 2010 Fig. 8b); overlay to check (own code)."""
from PIL import Image, ImageDraw
import json
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
im=Image.open(R+'figures/kentrosaurus_standing_posture_mallison2010_fig8.png').convert('RGB')
bar=(278,376); mm=500/(bar[1]-bar[0]); hip=(428,331)
col=[(51,291),(62,308),(75,325),(88,337),(101,348),(114,358),(126,366),(139,372),(152,373),(168,370),(185,364),(209,362),(233,361),(255,354),(282,340),(300,338),(318,334),(337,330),(368,328),(400,327),(440,327),(487,328),(520,328),(570,328),(620,328),(670,327),(720,326),(770,325),(812,324)]
hind=[hip,(431,446),(431,522)]; fore=[(163,425),(161,488),(165,532)]
A=lambda p:[round((hip[0]-p[0])*mm,1),round((hip[1]-p[1])*mm,1)]
out=dict(column=[A(p) for p in col],hind=[A(p) for p in hind],fore=[A(p) for p in fore],mm_per_px=mm)
s=2.25; c=im.crop((0,262,886,542)).resize((int(886*s),int(280*s)),Image.LANCZOS); d=ImageDraw.Draw(c); q=lambda p:(p[0]*s,(p[1]-262)*s)
d.line([q(p) for p in col],fill=(230,0,0),width=3)
for p in col: x,y=q(p); d.ellipse([x-4,y-4,x+4,y+4],outline=(230,0,0),width=2)
for L in(hind,fore):
    d.line([q(p) for p in L],fill=(0,90,220),width=3)
    for p in L: x,y=q(p); d.ellipse([x-6,y-6,x+6,y+6],outline=(0,90,220),width=3)
c.save(R+'figures/overlay_kentrosaurus_standing_posture.png'); json.dump(out,open(R+'work/kentro_posture.json','w')); print(json.dumps(out))
