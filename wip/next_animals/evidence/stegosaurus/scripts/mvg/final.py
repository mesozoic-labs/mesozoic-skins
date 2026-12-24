"""Final recommended stride: tables + stick figures (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import numpy as np, json
from gait import *
from PIL import Image, ImageDraw
W='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work/'
p=dict(P,S=1.15,T=2.0,Dh=.74,Df=.70,hip=1.435,sh=.793,ahead_h=.43,ahead_f=.345,bobh=.022,bobs=.018,roll=2.2)
c=check(p,400); print({k:[round(float(x),1) for x in v] for k,v in c.items()})
STAND=dict(thigh=3.8,shank=-10.6,knee=165.6,meta=18.3,upper=-35.7,fore=8.6,elbow=135.7,hand=9.9)
tab={}
for k in('LH','LF'):
    rows=[]
    for i in range(21):
        q=(i*.05)%1 if i<20 else .9999; a=limb((q+p['phase'][k])%1,p,k)
        rows.append(dict(share=round(i*.05,2),time_from_left_hind_landing=round((i*.05+p['phase'][k])%1,2),on_ground=bool(a['down']),toe_joint_ahead=round(a['x'],3),lift=round(max(0,a['z']),3),sole=round(float(a['pitch']),1),
          upper=round(a['up'],1),lower=round(a['low'],1),inner=round(a['inn'],1),end=round(float(a['meta']),1),joint_height=round(float(a['jz']),3)))
    tab[k]=rows
    for r in rows: print(k,list(r.values()))
t,F,cx,cy,X,Y=com_sway(p)
i5=[int(round(j*.05*len(t))) for j in range(20)]
nfeet=sum((F[k]>0) for k in F); print('feet on the ground: share of time with 2,3,4:',[(n,round(float(np.mean(nfeet==n)),3)) for n in(1,2,3,4)])
bod=[]
for j in range(20):
    tt=j*.05; z1,z2,r1,r2,yw=body(tt,p,0); 
    bod.append(dict(t=round(tt,2),hips=round(float(z1),3),shoulders=round(float(z2),3),roll_hips=round(float(r1),2),roll_shoulders=round(float(r2),2),yaw_hips=round(float(yw),2),pitch=round(float(np.degrees(np.arctan2(z2-z1,p['W']))-np.degrees(np.arctan2(p['sh']-p['hip'],p['W']))),2),sway=round(float(Y[i5[j]]),3),
      load=dict((k,round(float(F[k][i5[j]]),2)) for k in F)))
    print(list(bod[-1].values()))
print('com height range',np.ptp([ .65*body(a,p,0)[0]+.35*body(a,p,0)[1] for a in np.linspace(0,1,200)]))
print('hip L height range',min(limb(a,p,'LH')['jz'] for a in np.linspace(0,1,200)),max(limb(a,p,'LH')['jz'] for a in np.linspace(0,1,200)))
json.dump(dict(par={k:v for k,v in p.items()},tab=tab,body=bod),open(W+'gait.json','w'),indent=1)
# stick figures, 10 steps
im=Image.new('RGB',(2000,1150),'white'); d=ImageDraw.Draw(im); sc=235
for n in range(10):
    t0=n*.1; ox=70+(n%5)*390; oy=540+(n//5)*560
    q=lambda x,z:(ox+(x+.45)*sc*.72,oy-z*sc*.72*1.0)
    d.line([q(-.9,0),q(2.0,0)],fill=(120,120,120))
    z1,z2,r1,r2,yw=body(t0,p,0); d.line([q(0,z1),q(p['W'],z2)],fill=(0,0,0),width=3)
    for k,col in(('RH',(150,170,230)),('RF',(230,170,150)),('LH',(20,40,160)),('LF',(170,40,20))):
        a=limb(t0,p,k); hd=k[1]=='H'; X0=(0 if hd else p['W'])+a['jx']; l1=p['l1'] if hd else p['u1']; b=np.radians(a['up'])
        J=(X0,a['jz']); Kn=(X0+l1*np.sin(b),a['jz']-l1*np.cos(b)); base=0 if hd else p['W']; A=(base+a['ank'][0],a['ank'][1]); ref=p['hr'] if hd else p['fr']; M=(base+a['x'],ref+a['z'])
        ph=np.radians(a['pitch']); tl=.07 if hd else .05; hl=.14 if hd else .05
        tph=max(0,ph) if a['down'] else ph*.6
        toe=(M[0]+tl*np.cos(0 if a['down'] and ph>0 else ph),M[1]-ref*.9-(0 if a['down'] and ph>0 else tl*np.sin(ph)))
        d.line([q(*J),q(*Kn),q(*A),q(*M),q(*toe)],fill=col,width=4)
        for pt in(J,Kn,A,M): x,y=q(*pt); d.ellipse([x-3,y-3,x+3,y+3],fill=col)
    d.text((ox,oy+12),'%.0f %%'%(t0*100),fill=(0,0,0))
im.save(W+'gait_sticks.png')
