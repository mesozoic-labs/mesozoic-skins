"""Bartol, Patterson & Mann 2001, Fig. 3: the curves are thin filled shapes in the PDF. Read them in the units of the
axes, check them on the page, and work out one mean jet cycle from the three jets."""
import json, warnings
warnings.filterwarnings("ignore")
import fitz, numpy as np
from PIL import Image, ImageDraw
D="/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/"
page=fitz.open(D+"papers/bartol2001/paper.pdf")[9]
dr=page.get_drawings()
# panel: first and last drawing, y of the upper and lower axis label, and what they stand for
P={"angle":(5,247,79.75,149.15,30,5),"fin":(250,368,174.75,243.7,1,-1),"mantle":(371,489,269.1,338.0,1.65,1.5),"speed":(492,609,359.25,428.2,3,-3),"accel":(612,730,449.0,517.9,40,-30)}
X0,X1=281.3,557.8
Z=20
def curve(i0,i1,lo=None,hi=None):
    cols={}
    im=Image.new("1",(int((X1-X0+4)*Z),int(100*Z)),0); d=ImageDraw.Draw(im); top=min(dr[i]["rect"].y0 for i in range(i0,i1+1))-2
    for i in range(i0,i1+1):
        if dr[i]["type"]!="f": continue
        pts=[(it[1].x,it[1].y) for it in dr[i]["items"] if it[0]=="l"]
        if len(pts)<3: continue
        m=np.mean([y for x,y in pts])
        if lo is not None and not (lo<=m<=hi): continue
        d.polygon([((x-X0+1)*Z,(y-top)*Z) for x,y in pts],fill=1)
    a=np.asarray(im); xs=[]; ys=[]
    for c in range(a.shape[1]):
        r=np.nonzero(a[:,c])[0]
        if len(r): xs.append(c/Z-1+X0); ys.append(r.mean()/Z+top)
    return np.array(xs),np.array(ys)
out={}
def put(name,xs,ys,panel):
    _,_,ya,yb,a,b=P[panel]
    t=(xs-X0)/(X1-X0)*2; v=a+(ys-ya)/(yb-ya)*(b-a)
    out[name]=(t,v)
for k in ("fin","mantle","speed","accel"): put(k,*curve(*P[k][:2]),k)
_,_,ya,yb,a,b=P["angle"]; mid=ya+(15-30)/(5-30)*(yb-ya)
put("mantle_angle",*curve(5,247,mid,200),"angle"); put("arm_angle",*curve(5,247,0,mid),"angle")
grid=np.round(np.arange(0.02,1.995,0.02),3)
tab={k:np.interp(grid,t,v) for k,(t,v) in out.items()}
json.dump({"t_s":grid.tolist(),**{k:np.round(v,4).tolist() for k,v in tab.items()}},open(D+"work/bartol3.json","w"))
for k,(t,v) in out.items(): print(k,len(t),"t",t.min().round(3),t.max().round(3),"min",v.min().round(3),"at",t[v.argmin()].round(3),"max",v.max().round(3),"at",t[v.argmax()].round(3))
# overlay on the page
S=3; pix=page.get_pixmap(matrix=fitz.Matrix(S,S)); im=Image.frombytes("RGB",(pix.width,pix.height),pix.samples); d=ImageDraw.Draw(im)
for k,(name) in {"fin":"fin","mantle":"mantle","speed":"speed","accel":"accel","mantle_angle":"angle","arm_angle":"angle"}.items():
    _,_,ya,yb,a,b=P[name]
    pts=[((X0+t/2*(X1-X0))*S,(ya+(v-a)/(b-a)*(yb-ya))*S) for t,v in zip(grid,tab[k])]
    for x,y in pts: d.ellipse([x-2,y-2,x+2,y+2],outline=(255,0,0))
im.crop((int(240*S),int(70*S),int(566*S),int(545*S))).save(D+"figures/swim_cycle_trace_lolliguncula_4.4cm_bartol2001_fig3_overlay.png")
