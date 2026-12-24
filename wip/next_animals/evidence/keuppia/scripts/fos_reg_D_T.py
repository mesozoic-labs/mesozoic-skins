"""Affine from drawing 2B (px) to Treatise photo (px): hand-picked pairs of the lower body, then the overlay to check arms."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import numpy as np, json
from fos_drawing import D,A
from PIL import Image, ImageDraw
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
pairs=[((653,745),(592,1950)),((663,700),(615,1848)),((668,694),(623,1828)),((655,683),(602,1802)),((656,640),(605,1702)),((648,650),(584,1720)),((668,660),(632,1765)),
 ((651,883),(570,2289)),((660,884),(606,2291)),((604,847),(447,2215)),((710,849),(713,2232)),((557,765),(351,2000)),((749,765),(803,2000)),
 ((613,468),(585,1290)),((583,517),(520,1430))]
use=pairs[:13]
P=np.array([[x,y,1] for (x,y),_ in use],float); Q=np.array([q for _,q in use],float)
M,res,rk,sv=np.linalg.lstsq(P,Q,rcond=None); r=P@M-Q
print('affine',M.T); print('residual px',np.round(r,1).tolist()); print('rms',np.sqrt((r**2).sum(1).mean()))
# similarity (scale, rotation, shift)
z=np.array([complex(*p) for p,_ in use]); w=np.array([complex(*q) for _,q in use])
zc,wc=z.mean(),w.mean(); a=((np.conj(z-zc))*(w-wc)).sum()/(abs(z-zc)**2).sum(); rr=a*(z-zc)+wc-w
print('sim scale',abs(a),'rot',np.degrees(np.angle(a)),'rms',np.sqrt((abs(rr)**2).mean()),np.round(abs(rr),1))
np.save(K+'work_fossils/holo/D2T_aff.npy',M.T); np.save(K+'work_fossils/holo/D2T_sim.npy',np.array([[a.real,-a.imag,(wc-a*zc).real],[a.imag,a.real,(wc-a*zc).imag]]))
T=Image.open(K+'work_fossils/t138/holo_overview_600.png').convert('RGB'); Z=2
for name in ('aff','sim'):
    MM=np.load(K+f'work_fossils/holo/D2T_{name}.npy'); f=lambda p:[tuple((MM@np.array([x,y,1]))*Z) for x,y in p]
    im=T.resize((T.width*Z,T.height*Z),Image.LANCZOS); d=ImageDraw.Draw(im)
    for n,p in D.items():
        q=f(p)
        if n in ('eye_left','eye_right','buccal_mass','leaked_ink','ink_sac','blade_left','blade_right'): q.append(q[0])
        d.line(q,fill=(255,0,0),width=2)
    for n,aa in A.items():
        for e,c in (('outer',(0,255,255)),('inner',(255,255,0)),('tip_dotted',(255,0,255))):
            if e in aa: d.line(f(aa[e]),fill=c,width=2)
    im.save(K+f'work_fossils/holo/D_on_T_{name}.png'); im.resize((im.width//2*7//10*1,im.height//2*7//10)).save(K+f'work_fossils/holo/D_on_T_{name}_small.png')
    im.crop((400,2900,1800,4704)).save(K+f'work_fossils/holo/D_on_T_{name}_low.png')
    im.crop((0,0,2436,2900)).resize((1218,1450),Image.LANCZOS).save(K+f'work_fossils/holo/D_on_T_{name}_top.png')
