from PIL import Image, ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
im=Image.open(B+'work_head/m76/pl2_300.png').convert('RGB'); k=3.15; s=352.8/100  # px per mm
# snout tip of view B about x=880, midline y=522 at the front ... refine: midline runs from (112,518) to (880,522)?
x0,y0,x1,y1=int(385*k),int(405*k),int(892*k),int(622*k)
c=im.crop((x0,y0,x1,y1)); f=1.0; print(c.size)
D=ImageDraw.Draw(c)
tipx=880.5*k-x0; my=521.0*k-y0
for d in range(0,460,10):
    X=tipx-d*s; D.line([(X,0),(X,c.height)],fill=(255,120,120) if d%50 else (255,0,0),width=1 if d%50 else 3)
    if d%50==0: D.text((X+3,3),str(d),fill=(255,0,0))
for y in range(-90,100,10):
    Y=my+y*s; D.line([(0,Y),(c.width,Y)],fill=(120,120,255) if y%50 else (0,0,255),width=1 if y%50 else 3)
    if y%50==0: D.text((3,Y+2),str(y),fill=(0,0,255))
c.save(B+'work_head/m76/pl2B_grid.png')
h=c.width//2
a=c.crop((h-40,0,c.width,c.height)); a.resize((1150,int(a.height*1150/a.width))).save(B+'work_head/m76/pl2B_front.png')
b=c.crop((0,0,h+40,c.height)); b.resize((1150,int(b.height*1150/b.width))).save(B+'work_head/m76/pl2B_rear.png')
