"""Numbers of the checked reconstruction and tests that its parts agree. mm, g, cm3."""
import json, numpy as np
from scipy.interpolate import PchipInterpolator as P
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
F=json.load(open(B+'fossils.json')); M=json.load(open(B+'movement.json')); S=json.load(open(B+'surface.json'))
ST=np.array([[r[0],r[2],r[3]] for r in F['recommendation']['body_stations']['rows']],float)
hw=P(ST[:,0],ST[:,1]); hh=P(ST[:,0],ST[:,2])
def vol_body(x0=-128,x1=0,k=None,n=4001):
    x=np.linspace(x0,x1,n); s=1.0 if k is None else k(x)
    return float(np.trapezoid(np.pi*hw(x)*hh(x)*s**2,x)/1000)
def perim(a,b): return np.pi*(3*(a+b)-np.sqrt((3*a+b)*(a+3*b)))
# squeeze: full effect between -120 and -40, fading to 0 at -24 and -128
def fade(x): return np.interp(x,[-128,-120,-40,-24],[0,1,1,0])
def vol_squeezed(f): return vol_body(k=lambda x:1+(f-1)*fade(x))
AR=np.array(S['recommendation']['arm']['width']['value'],float)[:,1:]   # distance, width, height
aw=P(AR[:,0],AR[:,1]); ah=P(AR[:,0],AR[:,2])
def vol_arm(L=188.0,n=2001):
    s=np.linspace(0,188,n); return float(np.trapezoid(np.pi/4*aw(s)*ah(s),s)/1000)*(L/188.0)
# suckers, corrected
SD=np.array([[8,3.75],[18.6,4.94],[27.8,4.56],[37,4.1],[46,3.7],[55,3.3],[65,2.8],[74,2.45],[83,2.2],[92,2.0],[101,1.8],[120,1.55],[147,1.15],[166,0.85],[184,0.35]],float)
sd=P(SD[:,0],SD[:,1])
def sucker_positions(ratio=1.2,first=8.0,last=186.0):
    p=[first]
    while True:
        d=float(sd(min(p[-1],184.0))); step=ratio*d
        for _ in range(4): step=ratio*(d+float(sd(min(p[-1]+step,184.0))))/2
        if p[-1]+step>last: break
        p.append(p[-1]+step)
    return np.array(p)
if __name__=='__main__':
    print('stated',F['recommendation']['body_stations']['volume_cm3'],F['recommendation']['body_stations']['mantle_part_cm3'])
    print('body volume -128..0',round(vol_body(),2),' -128..-8',round(vol_body(-128,-8),2),' mantle part to -24',round(vol_body(-128,-24),2),' to -32',round(vol_body(-128,-32),2),' to -36',round(vol_body(-128,-36),2))
    print('arm volume',round(vol_arm(),3))
    for f in (1.03,1.0,0.896): print('factor',f,'body volume',round(vol_squeezed(f),2),'change',round(vol_squeezed(f)-vol_squeezed(1.0),2))
    p=sucker_positions(); print('suckers per row',len(p),'first',p[:6].round(1),'last',p[-3:].round(1))
    for r in (1.0,1.2,1.5,1.8): print('  ratio',r,len(sucker_positions(r)))
    for k in (0.7,1.3):
        q=[8.0]
        while q[-1]<186: q.append(q[-1]+1.2*k*float(sd(min(q[-1],184))))
        print('  size x',k,len(q))
    for s in (8,18.6,27.8,37,46,55,65,74,92,120,147,166,184):
        D=float(sd(s)); rims=1.14*D+D; print(s,'D',round(D,2),'arm width',round(float(aw(s)),2),'both rims',round(rims,2),'over each side',round((rims-float(aw(s)))/2,2),'spacing',round(1.2*D,2))
    print('girth at -88',round(perim(25,21),1),'at -34',round(perim(hw(-34),hh(-34)),1))
