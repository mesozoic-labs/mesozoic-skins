"""Walk of Allosaurus: sagittal chain from mv_walk2 with limits on the swing, then balance, sway and three axes of the hip.
Reads joint distances from the command line or from work_move/legs.json. Writes work_move/walk_table.json."""
import numpy as np, json, sys, os
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
import mv_walk2 as M
W0='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_move/'
R=np.pi/180
class V(M.W):
    def cost(s,v):
        r=super().cost(v); th,sh,me,ov=s.full(v); P=s.P; air=~s.on
        k=th-sh; an=me-sh
        more=[np.clip(me[air]-P['memax'],0,None)*.06,np.clip(an-P['anmax'],0,None)*.06,np.clip(k-P['knmax'],0,None)*.06]
        return np.concatenate([r]+[np.ravel(x) for x in more])
def cop(P,t):
    """where the ground pushes under the left foot, ahead of the flat place of its toe base, and its share of the weight"""
    D=P['D']; c=np.interp(t,np.array([0,.12,.5,.85,1])*D,[-.02,.07,.155,.25,.32])*P['foot']/.36
    d2=D-.5
    e=lambda u: (lambda q:q*q*(3-2*q))(np.clip(u,0,1))
    load=np.where(t<D,e(t/d2)*e((D-t)/d2),0); return c,load
def balance(P,n=400):
    """even walk: mean push = mean place of the body. Gives the needed place of the toe base at mid stance and the paths."""
    t=np.arange(n)/n; g=9.81; T=P['T']; hc=P['hcom']
    x=np.zeros(n); y=np.zeros(n); tot=np.zeros(n)
    for side,late in ((1,0),(-1,.5)):
        u=(t-late)%1; c,l=cop(P,u); k=np.floor(t-late)
        px=P['S']*(k+late)+c; x+=l*px; y+=l*side*(P['w']/2+P['out']); tot+=l
    x/=tot; y/=tot
    dx=x-P['S']*t; 
    def carried(q):
        f=np.fft.rfft(q); w=2*np.pi*np.fft.rfftfreq(n,T/n); return np.fft.irfft(f/(1+hc/g*w*w),n)
    cx,cy=carried(dx-dx.mean()),carried(y)
    # print (toe base flat place) lies at P.S*k ; body com lies at S t + dx.mean() + cx ; hips = com - P.com
    return t,dx.mean(),cx,cy,y,x
def run(P):
    w=V(P); w.run(); return w
def at(a,t,n): return np.interp(t%1,np.arange(n+1)/n,np.r_[a,a[0]])
if __name__=='__main__':
    P=dict(M.P); P.update(w=.14,memax=50,anmax=84,knmax=84,com=.19,hcom=1.50,foot=.375,out=.01,yh=.17,yaw=3.,roll=1.8,pitch=.7)
    if os.path.exists(W0+'legs.json'): P.update(json.load(open(W0+'legs.json')))
    P.update({k:v for k,v in M.params(sys.argv[1:]).items() if k in [a.split('=')[0] for a in sys.argv[1:]]})
    t,mean,cx,cy,py,px=balance(P)
    # at t=0 the left toe base lies at 0; the body at mean+cx, hips at mean - com : so toe base ahead of the hips at landing = com-mean ; at mid stance
    P['mid']=float(P['com']-mean-P['S']*P['D']/2) if 'midfix' not in P else P['midfix']
    print('toe base ahead of the hips: landing %.3f, mid stance %.3f; speed %.2f m/s, Froude %.3f, stride/hip %.2f'%(P['com']-mean,P['mid'],P['S']/P['T'],(P['S']/P['T'])**2/9.81/P['H'],P['S']/P['H']))
    print('sway of the body +-%.3f m, push +-%.3f; surge +-%.3f m = speed +-%.1f %%'%(np.abs(cy).max(),np.abs(py).max(),np.abs(cx).max(),100*np.abs(np.gradient(cx,P['T']/len(t))).max()/(P['S']/P['T'])))
    P['surge']=float(np.abs(cx).max())
    w=run(P); M.show(w)
    np.savez(W0+'walk3.npz',v=w.v,P=json.dumps(P),cx=cx,cy=cy)
