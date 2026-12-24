import json,numpy as np
from PIL import Image, ImageDraw
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/kaz/'
F=dict(a='p4_24',b='p4_00',c='p4_06',d='p4_13',e='p4_19',f='p4_27',g='p4_03',h='p4_09',i='p4_16',j='p4_23')
# axes: thick black lines of frame j
a=np.array(Image.open(R+'p4_23.png').convert('L')); blk=a<40
def end(x0,x1,y0,y1): ys,xs=np.nonzero(blk[y0:y1,x0:x1]); return xs+x0,ys+y0
# X axis line runs from about (264,221) to (321,802); Y axis from there to (978,752); Z axis from (264,221) to (263,104)
for nm,(p,q) in dict(X=((264,221),(321,802)),Y=((321,802),(978,752)),Z=((263,104),(264,221))).items():
    t=np.linspace(0,1,41); pts=[]
    for s in t:
        x=p[0]+(q[0]-p[0])*s; y=p[1]+(q[1]-p[1])*s
        x0,x1,y0,y1=(int(x-8),int(x+9),int(y),int(y)+1) if abs(q[1]-p[1])>abs(q[0]-p[0]) else (int(x),int(x)+1,int(y-8),int(y+9))
        yy,xx=np.nonzero(blk[max(y0,0):y1,max(x0,0):x1])
        if len(xx): pts.append((s,(xx.mean()+x0),(yy.mean()+y0)))
    pts=np.array(pts); print(nm,len(pts),pts[0].round(1),pts[-1].round(1))
