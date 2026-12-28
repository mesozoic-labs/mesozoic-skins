# Picture of the scale check: plate borders on panel B, frame of panel D found again in panel C, ruler marks in C.
from PIL import Image, ImageDraw, ImageFont
import json, statistics as st
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
im=Image.open(B+'papers/hendrickx2022/figs/p17-000.png').convert('RGB'); k=1894/1700
f=ImageFont.load_default(size=22)
b=im.crop((8,239,891,508)); b=b.resize((b.width*2,b.height*2),Image.LANCZOS); d=ImageDraw.Draw(b)
X=[110,285,465,650,808,970,1130,1295,1445,1592,1752]
Y=[(270,410),(330,410),(235,410),(245,400),(330,410),(300,400),(245,390),(270,380),(215,350),(185,300),(215,300)]
for x,(a,c) in zip(X,Y): d.line([(x,a),(x,c)],fill=(0,220,255),width=3)
gap=[q-p for p,q in zip(X,X[1:])]; bar=211
d.text((20,480),f'plate borders: mean {st.mean(gap)/bar:.2f} x the bar ({min(gap)/bar:.2f} to {max(gap)/bar:.2f})',fill=(0,0,0),font=f)
c=im.crop((int(960*k),int(130*k),int(1410*k),int(452*k))); ox,oy=int(960*k),int(130*k); c=c.resize((c.width*2,c.height*2),Image.LANCZOS); e=ImageDraw.Draw(c)
w,h=(int((1688-1420)*k/2.85),int((380-95)*k/2.85)); x,y=1130-ox,213-oy; e.rectangle([2*x,2*y,2*(x+w),2*(y+h)],outline=(0,220,255),width=3)
W=max(b.width,c.width); o=Image.new('RGB',(W,b.height+c.height+20),(255,255,255)); o.paste(b,(0,0)); o.paste(c,(0,b.height+20)); g=ImageDraw.Draw(o)
g.multiline_text((c.width+30,b.height+60),'Panel C with its millimetre ruler:\n68.4 px = 10 marks.\nBlue frame: panel D found again\nby picture matching, D is drawn\n2.85 times larger.\nSo the "1 cm" bar of D (121 px)\nis 6.2 mm long.',fill=(0,0,0),font=f)
o.save(B+'figures/check_scale_bars_concavenator_hendrickx2022_fig9.png'); print(o.size, st.mean(gap)/2, [round(v/bar,2) for v in gap])
