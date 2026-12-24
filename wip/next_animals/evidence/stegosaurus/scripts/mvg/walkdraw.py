"""Draw the recommended walk with the real bones: 8 moments of one stride, seen from the left (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
from rig import *
import gait as G
from scipy.optimize import brentq
g=json.load(open(W+'gait.json')); p=g['par']; t_,F_,cx,cy,X_,Y_=G.com_sway(p)
def moment(t):
    z1,z2,r1,r2,yw=G.body(t,p,0); d=brentq(lambda a:-1.34*np.sin(a)-.638*np.cos(a)-(z2-z1),-.2,.2); L={}
    for k in('LH','RH','LF','RF'):
        a=G.limb(t,p,k); L[k]=dict(upper=a['up'],lower=a['low'],end=a['pitch'],dx=(a['jx'] if k[1]=='F' else 0))
    sway=float(np.interp(t,t_,Y_,period=1.))
    return pose(limb=L,pitch=np.degrees(d),rise=z1-1.48,roll=0,yaw=0),L,sway
if __name__=='__main__':
    box=(-3.,3.,-.05,2.6); res=150; ims=[]
    for i in range(8):
        t=i/8; (X,q),L,sw=moment(t); I=draw(X,'left',(-3.,3.,-.05,2.6),res,W+'tmp_w.png',text='%.0f %% of the stride (left hind foot lands at 0)  seen from the left'%(t*100)); ims.append(I)
        for s in 'LR':
            for fo in('foot_','hand_'): m=PT==fo+s; print('%.3f'%t,fo+s,'lowest z %.3f'%X[m][:,2].min(),'toe x %.3f'%X[m][:,0].max(),end=' | ')
        print('sway %.3f'%sw)
    w,h=ims[0].size; C=Image.new('RGB',(2*w,4*h),'white')
    for i,I in enumerate(ims): C.paste(I,((i%2)*w,(i//2)*h))
    C.save(W+'walk_bones.png'); print(C.size)
