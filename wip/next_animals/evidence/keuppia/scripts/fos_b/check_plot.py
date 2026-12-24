"""Draws the outlines of fossils.json itself on the photograph (last check)."""
import sys,json,io,contextlib; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
from PIL import Image,ImageDraw
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from fos_holo_mm import O,MM
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; D=json.load(open(K+'fossils.json'))
im=Image.open(K+'work_fossils/t138/holo_overview_600.png').convert('RGB'); d=ImageDraw.Draw(im)
col=lambda n:(255,140,0) if 'blade' in n else (30,90,255) if 'crust' in n else (255,255,0) if any(k in n for k in('eye','ink','buccal')) else (0,230,60) if 'gill' in n or 'muscle' in n else (0,255,255) if 'arm' in n else (255,0,0)
for n,o in D['outlines'].items():
    if not n.startswith('holotype_'): continue
    p=[(O[0]-y/MM,O[1]-x/MM) for x,y in o['points']]
    if 'suckers' in n: [d.ellipse([a-4,b-4,a+4,b+4],outline=(255,0,255),width=2) for a,b in p]; continue
    if o.get('closed'): p=p+p[:1]
    d.line(p,fill=col(n),width=3)
P=np.array(D['outlines']['holotype_body']['points']); q=np.r_[P,P[:1]]; print('area cm2',round(0.5*abs(np.dot(q[:-1,0],q[1:,1])-np.dot(q[1:,0],q[:-1,1]))/100,1))
im=im.resize((im.size[0]*3//4,im.size[1]*3//4)); im.save(K+'work_fossils/holo/json_check.png'); print(im.size)
