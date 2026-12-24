"""Quarry map of Sophie (M15 Fig 3): my count of the vertebrae and the middle of the plate bases, drawn on the figure."""
from PIL import Image,ImageDraw,ImageFont
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; k=2190/1906.
im=Image.open(E+'papers/maidment2015/figs/g003.png').convert('RGB'); s=1.6; im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); d=ImageDraw.Draw(im); f=ImageFont.load_default(20)
T=[(605,1280),(530,1200),(455,1120),(400,1030),(340,960),(290,880),(245,790),(225,695),(205,605),(180,515),(150,415),(140,325),(130,240),(125,150),(85,80)]
N=[(1830,215),(1740,190),(1620,180),(1530,175),(1435,175),(1315,170),(1210,210),(1145,290),(1090,360),(1085,460),(1085,570),(1095,690),(1090,795),(1100,900),(1085,1030),(1120,1165),(1145,1300),(1130,1415),(1120,1530)]
tl=lambda p:((30+p[0]*k/4)*s,(680+p[1]*k/4)*s); nk=lambda p:((800+(p[0]*k-1140)/3)*s,(560+p[1]*k/3)*s)
for i,p in enumerate(T): x,y=tl(p); d.text((x-34,y-10),str(20+i),fill=(200,0,0),font=f)
for i,p in enumerate(N): x,y=nk(p); d.text((x-12,y-12),('C%d'%(i+1)) if i<13 else 'D%d'%(i-12),fill=(255,255,255) if i>=13 else (160,0,0),font=f)
for n,p in {16:(620,1120),17:(365,750),18:(320,420)}.items(): x,y=tl(p); d.ellipse([x-8,y-8,x+8,y+8],fill=(230,0,0))
for n,p in {1:(1740,125),2:(1600,95),3:(1525,60),6:(1385,265),8:(1145,520),9:(1150,830),10:(1250,1232)}.items(): x,y=nk(p); d.ellipse([x-8,y-8,x+8,y+8],fill=(230,0,0))
im.save(E+'figures/overlay_quarry_map_fig3_vertebra_count_NHMUK_R36730.png'); print(im.size)
