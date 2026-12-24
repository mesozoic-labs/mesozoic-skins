"""Enlarged crops of the trackway map of Castanera et al. 2024 (Fig. S1) with a pixel grid for reading positions (own code)."""
from PIL import Image,ImageDraw,ImageFont
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/papers/castanera2024_tracks/supp/pg/h-02.png'
O='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work/'
I=Image.open(P).convert('RGB'); F=ImageFont.load_default(size=15)
def crop(name,x0,y0,x1,y1,k):
    c=I.crop((x0,y0,x1,y1)).resize(((x1-x0)*k,(y1-y0)*k),Image.LANCZOS); d=ImageDraw.Draw(c)
    for x in range((x0+49)//50*50,x1,50): d.line([(x-x0)*k,0,(x-x0)*k,c.size[1]],fill=(120,170,255),width=1); d.text(((x-x0)*k+2,2),str(x),fill=(0,0,200),font=F)
    for y in range((y0+49)//50*50,y1,50): d.line([0,(y-y0)*k,c.size[0],(y-y0)*k],fill=(120,170,255),width=1); d.text((2,(y-y0)*k+1),str(y),fill=(0,0,200),font=F)
    c.save(O+name); print(name,c.size)
crop('tg1.png',1380,2780,1700,3220,3)
crop('tg2.png',1400,2350,1760,2800,3)
crop('tg3.png',1560,1950,1860,2370,3)
crop('tg4.png',1590,1550,1850,1960,3)
crop('tg5.png',1700,1130,2020,1560,3)
crop('tg6.png',1860,700,2120,1140,3)
crop('tg7.png',1880,460,2120,720,3)
