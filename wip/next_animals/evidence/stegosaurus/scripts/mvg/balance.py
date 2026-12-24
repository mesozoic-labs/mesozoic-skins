"""Is the slow walk balanced? Centre of mass and point of support against the area between the standing feet (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import numpy as np, json
from gait import *
from scipy.spatial import ConvexHull
from axial import tail,S
def hullpts(p,t):
    pts=[]
    for k,off in p['phase'].items():
        hind=k[1]=='H'; D=p['Dh'] if hind else p['Df']; q=(t-off)%1
        if q<=D:
            x=(0 if hind else p['W'])+(p['ahead_h'] if hind else p['ahead_f'])-p['S']*q; y=(p['hy'] if hind else p['fy'])*(1 if k[0]=='L' else -1)
            a,b=(.17,.11) if hind else (.07,.10); cx=x-.05 if hind else x-.0      # half length, half width of the sole
            for an in np.linspace(0,2*pi,16,endpoint=False): pts.append((cx+a*np.cos(an),y+b*np.sin(an)))
    return np.array(pts)
def margin(pts,q):
    h=ConvexHull(pts); return -np.max(h.equations[:,:2]@np.asarray(q)+h.equations[:,2])      # + = inside, distance to the edge
def run(p):
    t,F,cx,cy,X,Y=com_sway(p); mc=[];ms=[]; mstat=[]
    for i in range(0,len(t),4):
        P_=hullpts(p,t[i]); mc.append(margin(P_,(cx[i],cy[i]))); ms.append(margin(P_,(X[i],Y[i]))); mstat.append(margin(P_,(p['com'],0.)))
    mc,ms,mstat=map(np.array,(mc,ms,mstat)); v=np.gradient(X,p['T']/len(t))
    return dict(sway=round(float(np.abs(Y).max()),3),left_most_at=round(float(t[Y.argmax()]),3),cop_y=round(float(np.abs(cy).max()),3),foreaft=round(float(np.ptp(X)/2),3),speed_change=round(float(np.abs(v).max()),3),cop_margin=round(float(mc.min()),3),com_outside=round(float((ms<0).mean()),3),com_worst=round(float(ms.min()),3),unswayed_outside=round(float((mstat<0).mean()),3),unswayed_worst=round(float(mstat.min()),3),hind_share=round(float(np.mean(F['LH']+F['RH'])),3))
if __name__=='__main__':
    p=dict(P,S=1.15,T=2.0,Dh=.74,Df=.70,hip=1.435,sh=.793,ahead_h=.43,ahead_f=.345,bobh=.022,bobs=.018,roll=2.2)
    for T in(1.6,2.0,2.6,3.5): print('T',T,run(dict(p,T=T)))
    for ph in(.17,.20,.25,.30,.45): print('same-side hand after foot',ph,run(dict(p,phase=dict(LH=0.,LF=ph,RH=.5,RF=.5+ph))))
    for d in(.76,.80): print('duty',d,run(dict(p,Dh=d,Df=d)))
    print('narrow .17/.24',run(dict(p,hy=.17,fy=.24)),'\nwide .285/.27 (standing prints)',run(dict(p,hy=.285,fy=.27)))
    for com in(.38,.50): print('com ahead',com,run(dict(p,com=com)))
    # tail to one side: shift of the centre of mass
    N=['CD%d'%i for i in range(1,47)]; x=np.array([S[n][0] for n in N]); s=x[0]-x; L=s[-1]+.02
    w=(1-s/L)**1.7+.02; w*=np.gradient(s); w=w/w.sum()*196; arm=np.interp(s,[0,.2,.55,.9,1.3,1.7,2.0,2.25,2.6],[4,8,9,8,5,2,1.5,6,1])*np.gradient(s); w=w+arm/arm.sum()*53
    base=np.array([S[n] for n in N]); print('tail centre of mass',(w[:,None]*base).sum(0)/w.sum())
    rec={1:0,**{i:2.5 for i in range(2,7)},**{i:4 for i in range(7,21)},**{i:5 for i in range(21,36)},**{i:4 for i in range(36,47)}}
    for f in(.5,.7,1.):
        o,sp=tail({i:1.5 for i in range(2,20)},{i:f*v for i,v in rec.items()}); q=np.array([o[i] for i in range(1,47)]); c=(w[:,None]*q).sum(0)/w.sum()
        print('strike %.1f of the limit, sum %.0f deg: tip'%(f,f*sum(rec.values())),q[-1].round(2),'spikes',{k:[round(float(a),2) for a in v] for k,v in sp.items()},'tail com',c.round(3),'body com shift',((c-(w[:,None]*base).sum(0)/w.sum())*249/1676).round(3))
