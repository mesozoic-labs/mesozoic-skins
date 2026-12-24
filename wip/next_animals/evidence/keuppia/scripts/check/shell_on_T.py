"""Lay the digitised shell outline (close-up) over the overview at the ruler scale and at the pack's scale."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from fos_shell import L_inner,L_patch,L_lower,R_inner,R_patch,R_lower
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
T=Image.open(K+'work_fossils/t138/holo_overview_600.png').convert('RGB'); x0,y0,x1,y1=400,2140,770,2330; z=4
base=ImageOps.autocontrast(T.crop((x0,y0,x1,y1)),cutoff=0.5).resize(((x1-x0)*z,(y1-y0)*z),Image.LANCZOS)
def lay(im,sx,sy,rot,c,col):
    d=ImageDraw.Draw(im); th=np.radians(rot); g0=np.array([1275.,1100.])   # middle between the two inner tips on the close-up
    for a in (L_inner+L_patch+L_lower+L_inner[:1],R_inner+R_patch+R_lower+R_inner[:1]):
        p=(np.array(a,float)-g0)*[sx,sy]; q=np.c_[p[:,0]*np.cos(th)-p[:,1]*np.sin(th),p[:,0]*np.sin(th)+p[:,1]*np.cos(th)]+c
        d.line([tuple((v-[x0,y0])*z) for v in q],fill=col,width=2)
a=base.copy(); lay(a,0.0929,0.0896,2,(586,2290),(255,0,0))
b=base.copy(); lay(b,0.1064,0.1064,2,(586,2290),(255,255,0))
W=Image.new('RGB',(a.width,a.height*2+6),'white'); W.paste(a,(0,0)); W.paste(b,(0,a.height+6)); W.save(K+'work_check/shell_on_T.png'); print(W.size)
