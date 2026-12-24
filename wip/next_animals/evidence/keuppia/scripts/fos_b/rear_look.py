"""Second look at the rock beside the rear of the holotype."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import numpy as np,io,contextlib,json
from PIL import Image,ImageDraw,ImageOps
with contextlib.redirect_stdout(io.StringIO()):
    from fos_holo_mm import O,MM
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
im=Image.open(sys.argv[1]).convert('RGB'); print(im.size,O)
g=json.load(open(K+'work_fossils/geo.json'))['O']; q=json.load(open(K+'work_fossils/geo2.json'))['Q']
x0,x1,y0,y1=-136,-78,-52,52
box=[int(O[0]-y1/MM),int(O[1]-x1/MM),int(O[0]-y0/MM),int(O[1]-x0/MM)]; print(box)
c=im.crop(box); s=2; c=c.resize((c.size[0]*s,c.size[1]*s),Image.LANCZOS); e=ImageOps.autocontrast(c,cutoff=1)
px=lambda p:[((O[0]-y/MM-box[0])*s,(O[1]-x/MM-box[1])*s) for x,y in p]
a=e.copy(); d=ImageDraw.Draw(a)
for n in ('body_left_edge','body_right_edge'): d.line(px(g[n]),fill=(255,0,0),width=2)
for n in ('blade_left','blade_right'): d.line(px(g[n]+g[n][:1]),fill=(255,140,0),width=2)
for sg in (1,-1):
    f=np.array(q['recommended_fin_left_top_view']); f=np.c_[f[:,0],sg*(f[:,1]+4)]; d.line(px(f),fill=(0,60,255),width=2)
w=Image.new('RGB',(e.size[0],e.size[1]*2+10),'white'); w.paste(e,(0,0)); w.paste(a,(0,e.size[1]+10)); w.save(K+'work_fossils/holo/rear_look.png'); print(w.size)
