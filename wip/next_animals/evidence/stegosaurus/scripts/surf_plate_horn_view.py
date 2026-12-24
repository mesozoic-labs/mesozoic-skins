import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
O={int(k):v for k,v in json.load(open(D+'work_surface/plate_horn2.json')).items()}
W,Hh=2000,1640; im=Image.new('RGB',(W,Hh),'white'); d=ImageDraw.Draw(im); f=ImageFont.load_default(17); F=ImageFont.load_default(20)
rows=[([1,2,3,4,5,6,7,8],1.0,390),([9,10,11,12],.86,890),([13,14,15],.72,1420),([16,17,18,19],.72,0)]
def one(n,ox,yb,k):
    q=O[n]; h=np.array(q['horn']); b=np.array(q['bone']); x0=h[:,0].min(); T=lambda P:[(ox+(a-x0)*k,yb-y*k) for a,y in P]
    d.polygon(T(h),fill=(226,200,150)); d.line(T(np.vstack([h,h[:1]])),fill=(120,70,10),width=2); d.polygon(T(b),fill=(160,172,184),outline=(60,80,110))
    w=np.ptp(h[:,0])*k; d.line([(ox-6,yb-q['skin']*k),(ox+w+6,yb-q['skin']*k)],fill=(205,30,30),width=2); d.text((ox,yb+6),'%d'%n,fill='black',font=f); return w
for ids,k,yb in rows[:3]:
    x=30
    for n in ids: x+=one(n,x,yb,k)+26
    if ids[0]==13:
        for n in (16,17,18,19): 
            if n==17: x0=x; x+=one(17,x,yb,k)+26; one(18,x0,yb-330,k); one(19,x0+190,yb-330,k); 
            elif n==16: x+=one(16,x,yb,k)+26
    dy=36 if ids[0]==13 else 0; d.line([(W-330,yb+18+dy),(W-330+200*k,yb+18+dy)],fill='black',width=6); d.text((W-330,yb+26+dy),'200 mm',fill='black',font=f)
d.text((30,1520),'Plates 1-19 of Sophie, bone outlines as in skeleton.json (from the photographs, base down): grey = bone, tan = recommended living horn outline (chosen), red = height at which the plate leaves the skin (chosen).',fill='black',font=F)
d.text((30,1550),'Front of the animal is to the RIGHT. Plate 14 is lost: scaled from the type (bone part). Dents of plates 7, 8, 10, 12 where the paper reports damage or plaster are filled.',fill='black',font=F)
im.save(D+'figures/plan_plate_horn_outlines_NHMUK_R36730.png'); print(im.size)
