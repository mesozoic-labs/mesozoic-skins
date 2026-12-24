"""Thin-plate warp drawing 2B -> Treatise photo. Pairs: lower body (13) + arm edges picked on the photo."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import numpy as np
from scipy.interpolate import RBFInterpolator
from fos_drawing import D,A
from PIL import Image, ImageDraw
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
body=[((653,745),(592,1950)),((663,700),(615,1848)),((668,694),(623,1828)),((655,683),(602,1802)),((656,640),(605,1702)),((648,650),(584,1720)),((668,660),(632,1765)),
 ((651,883),(570,2289)),((660,884),(606,2291)),((604,847),(447,2215)),((710,849),(713,2232)),((557,765),(351,2000)),((749,765),(803,2000))]
arms=[ # III left outer edge = pale line of the photo
 ((561,480),(395,1300)),((552,460),(370,1250)),((529,380),(322,1058)),((516,300),(280,861)),((497,222),(233,669)),((482,165),(195,529)),((475,135),(172,430)),
 # III right outer edge = dark line of the photo
 ((796,213),(1013,659)),((781,280),(972,822)),((763,380),(903,1067)),((750,428),(868,1184)),((809,158),(1040,525)),
 # IV right left edge (pale line) and right edge (dark line)
 ((645,190),(620,597)),((642,220),(614,670)),((640,245),(604,731)),((638,270),(592,792)),((635,300),(585,866)),((659,154),(655,510)),((658,200),(662,640))]
pairs=body+arms
P=np.array([p for p,_ in pairs],float); Q=np.array([q for _,q in pairs],float)
tps=RBFInterpolator(P,Q,kernel='thin_plate_spline',smoothing=300,degree=1)
r=tps(P)-Q; print('rms',np.sqrt((r**2).sum(1).mean())); print(np.round(r,0).astype(int).tolist())
def warp(p): return tps(np.array(p,float))
if __name__=='__main__':
    Z=2
    for src,out in (('t138/holo_overview_600.png','TPS_photo'),('holo/map_comb.png','TPS_map')):
        T=Image.open(K+'work_fossils/'+src).convert('RGB'); im=T.resize((T.width*Z,T.height*Z),Image.LANCZOS); d=ImageDraw.Draw(im)
        f=lambda p:[tuple(q*Z) for q in warp(p)]
        for n,p in D.items():
            q=f(p)
            if n in ('eye_left','eye_right','buccal_mass','leaked_ink','ink_sac','blade_left','blade_right'): q.append(q[0])
            d.line(q,fill=(255,0,0),width=2)
        for n,aa in A.items():
            for e,c in (('outer',(0,255,255)),('inner',(255,255,0)),('tip_dotted',(255,0,255))):
                if e in aa: d.line(f(aa[e]),fill=c,width=2)
        im.resize((im.width*35//100,im.height*35//100),Image.LANCZOS).save(K+f'work_fossils/holo/{out}_small.png')
        im.crop((0,0,2436,2900)).resize((1218,1450),Image.LANCZOS).save(K+f'work_fossils/holo/{out}_top.png')
