# shared helpers: skin of the recommended animal from the tables alone (stations or section outlines, limb slices)
import json, numpy as np
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
U=np.linspace(0,1,101)
class Skin:
    def __init__(s, rec, outlines=None, mode='outline'):
        st=rec['body_stations']; s.x=np.array([q['x'] for q in st]); s.top=np.array([q['top'] for q in st]); s.bot=np.array([q['bottom'] for q in st])
        s.hw=np.array([q['half_width'] for q in st]); s.wz=np.array([q['widest_at_z'] for q in st]); s.zone=[q['zone'] for q in st]
        W=[]
        for i,q in enumerate(st):
            if mode=='outline':
                k='section_skin_x%+.2f'%q['x']
                if k not in outlines: k=min((n for n in outlines if n.startswith('section_skin_x')),key=lambda n:abs(float(n.split('_x')[1])-q['x']))
                P=np.array(outlines[k]['points'])/1000; P=P[P[:,0]>=-1e-6]; o=np.argsort(P[:,1]); z=P[o,1]; y=P[o,0]
                zz=q['bottom']+U*(q['top']-q['bottom']); W.append(np.interp(zz,z,y))
            else:
                zz=q['bottom']+U*(q['top']-q['bottom']); a=np.where(zz>q['widest_at_z'],q['top']-q['widest_at_z'],q['widest_at_z']-q['bottom'])
                n=superexp(q.get('fill',np.pi/4)); W.append(q['half_width']*np.clip(1-(np.abs(zz-q['widest_at_z'])/a)**n,0,1)**(1/n))
        s.W=np.array(W)
        s.hind=rec['limb_slices']['hind_left']; s.fore=rec['limb_slices']['fore_left']
    def at(s,x):
        t=np.interp(x,s.x,s.top); b=np.interp(x,s.x,s.bot); return t,b
    def body_out(s,P):
        """positive = metres outside the body sideways/up/down (approx.), negative = inside"""
        x=P[:,0]; y=np.abs(P[:,1]); z=P[:,2]; i=np.clip(np.searchsorted(s.x,x)-1,0,len(s.x)-2); f=np.clip((x-s.x[i])/(s.x[i+1]-s.x[i]),0,1)
        t=s.top[i]*(1-f)+s.top[i+1]*f; b=s.bot[i]*(1-f)+s.bot[i+1]*f; u=(z-b)/(t-b)
        j=np.clip((u*100).astype(int),0,99); g=np.clip(u*100-j,0,1)
        w=(s.W[i,j]*(1-g)+s.W[i,j+1]*g)*(1-f)+(s.W[i+1,j]*(1-g)+s.W[i+1,j+1]*g)*f
        d=y-w; d=np.where(u>1,np.maximum(z-t,0)+np.maximum(d,0),d); d=np.where(u<0,np.maximum(b-z,0)+np.maximum(d,0),d); return d,t,b,w
    def limb_out(s,P,which):
        L=s.hind if which=='hind' else s.fore; zz=np.array([q['z'] for q in L])[::-1]
        g=lambda k: np.interp(P[:,2],zz,np.array([q[k] for q in L])[::-1])
        xr,xf,yi,yo=g('x_rear'),g('x_front'),g('y_inner'),g('y_outer'); y=np.abs(P[:,1])
        ax=(xf-xr)/2; ay=(yo-yi)/2; r=(np.abs((P[:,0]-(xf+xr)/2)/ax)**2.4+np.abs((y-(yo+yi)/2)/ay)**2.4)**(1/2.4)
        d=(r-1)*np.minimum(ax,ay); d[(P[:,2]>zz.max())|(P[:,2]<zz.min()-.02)]=9; return d
def superexp(fill):
    from math import gamma
    fs=lambda n: gamma(1+1/n)**2/gamma(1+2/n)
    lo,hi=1.0,8.0
    for _ in range(50):
        m=(lo+hi)/2
        if fs(m)<fill: lo=m
        else: hi=m
    return (lo+hi)/2
def load():
    s=json.load(open(B+'skeleton.json')); return s,s['recommendation'],s['outlines']
