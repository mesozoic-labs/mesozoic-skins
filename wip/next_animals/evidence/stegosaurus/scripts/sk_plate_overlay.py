import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from sk_plates_fig import seg; import json
from sk_plate_fit_lib import *
from PIL import Image,ImageDraw,ImageFont
S=load(False); fit=json.load(open(OUT+'plate_fit.json'))
res=8000; cells=[]
cache={}
for n in range(1,20):
    r=PL[n]; P=S['V'][S['vr']==r]; o,f,u,nn=plane(P)
    T=S['V'][S['F'][S['fr']==r]]-o; tri=np.stack([T@f,T@u],-1)
    H=560; I=Image.new('RGB',(H,H),'white'); d=ImageDraw.Draw(I)
    px=lambda q:[(H/2-x*res,H/2-y*res) for x,y in q]      # forward to the LEFT, up up (seen from the animal's left)
    for t in tri: d.polygon(px(t),fill=(205,205,205))
    if str(n) in fit:
        b=fit[str(n)]
        if b['fig'] not in cache: cache[b['fig']]=seg(b['fig'])
        im,lab,comps=cache[b['fig']]
        c=place(contour(lab==b['comp']),b)
        d.line(px(np.r_[c,c[:1]]),fill=(220,0,0),width=1)
    d.text((8,8),f"plate {n}  rank {r}  "+(f"{b['side']} rot {b['rot']:.0f} err {b['err']*0.1:.1f}mm" if str(n) in fit else ''),fill=(0,0,0),font=ImageFont.load_default(size=16))
    s=0.01*res; d.line([(20,H-20),(20+s,H-20)],fill=(0,0,0),width=4)
    cells.append(I)
W0=5; sh=Image.new('RGB',(W0*560,4*560),'white')
for i,I in enumerate(cells): sh.paste(I,((i%W0)*560,(i//W0)*560))
sh.save(OUT+'plate_overlay.png'); print(sh.size)
