"""The recommended walk with the recommended skeleton, toes and fingers bent up while the sole rolls: 8 moments of a stride from the left, and the lowest
point of every foot at 40 moments (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import rec, rig
from walkdraw import *
T=json.load(open(W+'gait_table.json')); par=T['par']
def toe(k,t):                                   # toe bend of the table, interpolated
    r=np.array(T['rows']['L'+k[1]],float); s=(t-par['phase'][k])%1; return float(np.interp(s,r[:,0],r[:,11]))
def bent(X,q,L,t):
    for k in('LH','RH','LF','RF'):
        s,hind=k[0],k[1]=='H'; m=np.flatnonzero(PT==('foot_' if hind else 'hand_')+s); a=q[('ankle' if hind else 'wrist')+s]; off=np.array(par['ha'] if hind else par['fa']); e=L[k]['end']
        R=Ry(np.radians(e)); loc=(X[m]-a)@R; tj=np.array([-off[0],0,-off[1]]); ahead=(loc[:,0]>tj[0]+.004)   # foot frame, toe joint
        loc[ahead]=(loc[ahead]-tj)@Ry(-np.radians(toe(k,t))).T+tj; X[m]=loc@R.T+a
    return X
if __name__=='__main__':
    if sys.argv[1]=='check':
        low={k:[] for k in('foot_L','foot_R','hand_L','hand_R')}
        for i in range(20):
            t=i/20; (X,q),L,sw=moment(t); X=bent(X,q,L,t)
            for k in low: low[k].append(round(float(X[PT==k][:,2].min())*1000))
        for k,v in low.items(): print(k,v)
    else:
        ims=[]
        for i in range(8):
            t=i/8; (X,q),L,sw=moment(t); X=bent(X,q,L,t); ims.append(draw(X,'left',(-3.,3.,-.05,2.6),150,W+'tmp_w.png',text='%.0f %% of the stride (left hind foot lands at 0), seen from the left'%(t*100)))
        w,h=ims[0].size; C=Image.new('RGB',(2*w,4*h),'white')
        for i,I in enumerate(ims): C.paste(I,((i%2)*w,(i//2)*h))
        C.save(FG+'computed_walk_eight_moments_from_left.png'); print(C.size)
