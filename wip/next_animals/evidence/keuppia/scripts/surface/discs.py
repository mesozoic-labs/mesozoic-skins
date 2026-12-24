# sucker discs of Keuppia levante LI2011 (Fuchs, Hoffmann & Klug 2021, Fig. 1k; bar 10 mm = 436 px at 600 dpi)
import json, numpy as np
from PIL import Image, ImageDraw
from skimage import filters
base='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/f21/'
PX=43.6
# name, centre x, centre y (px in fig1k.png), full long axis, full short axis (px), angle of the long axis (deg, image y down)
D=[('a',683,893,160,84,10,'outer file'),
   ('b',848,852,96,84,0,'inner file'),
   ('c',898,948,128,96,20,'outer file'),
   ('d',1072,912,112,90,10,'inner file'),
   ('e',1143,986,138,74,10,'outer file'),
   ('f',1377,1036,116,86,12,'outer file'),
   ('g',1604,1092,160,92,20,'outer file')]
def ell(cx,cy,A,B,ang,n=72):
    t=np.linspace(0,2*np.pi,n,endpoint=False); a=np.radians(ang)
    x=A/2*np.cos(t); y=B/2*np.sin(t)
    return np.c_[cx+x*np.cos(a)-y*np.sin(a), cy+x*np.sin(a)+y*np.cos(a)]
if __name__=='__main__':
    im=Image.open(base+'fig1k.png').convert('RGB')
    box=(540,740,1880,1240); z=1.5
    c=np.asarray(im.crop(box)).astype(float)
    g=filters.gaussian(c,1.6,channel_axis=2,preserve_range=True)
    v=np.clip((g/115.0)**0.85,0,1)
    o=Image.fromarray((v*255).astype('uint8')).resize((int(1340*z),int(500*z)),Image.LANCZOS)
    o2=o.copy(); d=ImageDraw.Draw(o2)
    for n,cx,cy,A,B,ang,f in D:
        P=(ell(cx,cy,A,B,ang)-[box[0],box[1]])*z
        d.line([tuple(p) for p in P]+[tuple(P[0])],fill=(255,0,0) if 'outer' in f else (255,140,0),width=2)
        d.text(((cx-box[0])*z-3,(cy-box[1])*z-6),n,fill=(255,0,0))
    both=Image.new('RGB',(o.width,o.height*2+6)); both.paste(o,(0,0)); both.paste(o2,(0,o.height+6))
    d=ImageDraw.Draw(both); d.line([(20,o.height-20),(20+PX*z*5,o.height-20)],fill=(255,255,255),width=4); d.text((22,o.height-38),'5 mm',fill=(255,255,255))
    both.save(base+'discs_overlay.png')
    u=np.array([1604-683,1092-893.]); u/=np.hypot(*u); nrm=np.array([-u[1],u[0]])
    print('direction of the outer file',u)
    for n,cx,cy,A,B,ang,f in D: print(n,f,'long %.2f mm short %.2f mm'%(A/PX,B/PX),'along %.2f mm across %.2f mm'%(np.dot([cx-683,cy-893],u)/PX,np.dot([cx-683,cy-893],nrm)/PX))
