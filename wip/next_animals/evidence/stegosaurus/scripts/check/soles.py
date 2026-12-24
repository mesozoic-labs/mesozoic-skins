# place the soles over the posed foot and hand bones (left side), find size and place that cover the bones
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
from body import *
from PIL import Image,ImageDraw
from skimage.measure import points_in_poly
z=np.load(B+'standing_bones_sophie.npz',allow_pickle=True); v=z['v'].astype(float); f=z['f']; b=z['bone']; names=[str(n) for n in z['names']]
S=json.load(open(B+'surface.json'))['outlines']; Sk=json.load(open(B+'skeleton.json')); J={j['name']:j['position'] for j in Sk['recommendation']['joints']}
tips=[q for q in Sk['measurements'] if q['id']=='FOOT_toe_tips'][0]['value']
def left(name):  # right foot outline seen from above -> left foot (mirror y), mm
    O=np.array(S[name]['points'],float).copy(); O[:,1]*=-1; return O
def segd(P,O):
    d=np.full(len(P),1e9)
    for a,bb in zip(O,np.roll(O,-1,0)):
        e=bb-a; t=np.clip(((P-a)@e)/(e@e+1e-12),0,1); d=np.minimum(d,np.hypot(*(P-a-t[:,None]*e).T))
    return np.where(points_in_poly(P,O),d,-d)
def place(O,ang,cx,cy,c0): 
    a=np.radians(ang); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); return (O-c0)@R.T/1000+np.array([cx,cy])
im=Image.new('RGB',(1300,760),'white'); dr=ImageDraw.Draw(im)
for k,(bn,sole,zmax,ang,off) in enumerate((('foot_L','plan_sole_hindfoot_right',.06,0,(-.30,.05)),('hand_L','plan_sole_forefoot_right',.06,20,(1.05,.05)))):
    P=v[np.unique(f[b==names.index(bn)])]; Q=P[P[:,2]<zmax][:,:2]
    if bn=='foot_L': Q=np.r_[Q,np.array(tips)[:,:2]]
    O=left(sole); L,W=np.ptp(O,0); best=None
    for sx in (.80,.85,.9,.95,1.0,1.05,1.1,1.15):
        for sy in (1.0,1.05,1.1):
            Os=O*[sx,sy]; c0=np.array([Os[:,0].mean(),Os[:,1].mean()])
            for cx in np.arange(Q[:,0].mean()-.12,Q[:,0].mean()+.08,.01):
                for cy in np.arange(.24,.31,.01):
                    m=segd(Q[::9],place(Os,ang,cx,cy,c0)).min()*1000
                    if best is None or m-60*abs(sx-1)-60*abs(sy-1)>best[0]: best=(m-60*abs(sx-1)-60*abs(sy-1),m,sx,sy,cx,cy)
    print(bn,'outline',L,W,'best cover (mm)',best)
    _,m,sx,sy,cx,cy=best; Os=O*[sx,sy]; c0=np.array([Os[:,0].mean(),Os[:,1].mean()]); Pn=place(Os,ang,cx,cy,c0); print('   world x %.3f..%.3f y %.3f..%.3f size along foot %.0f x %.0f'%(Pn[:,0].min(),Pn[:,0].max(),Pn[:,1].min(),Pn[:,1].max(),L*sx,W*sy))
    T=lambda A: [((q[0]-off[0])*1500+20+k*640,700-(q[1]-off[1])*1500) for q in A]
    for q in T(P[:,:2][::2]): dr.point(q,fill='gray')
    for q in T(Q): dr.ellipse((q[0]-1,q[1]-1,q[0]+1,q[1]+1),fill='red')
    dr.line(T(Pn)+T(Pn[:1]),fill='blue',width=2)
    for n,p in J.items():
        if ('toe' in n and bn=='foot_L') or ('finger' in n and bn=='hand_L') or (n=='ankle' and bn=='foot_L') or (n=='wrist' and bn=='hand_L'): q=T([p])[0]; dr.text(q,n[:16],fill='black'); dr.ellipse((q[0]-3,q[1]-3,q[0]+3,q[1]+3),fill='green')
im.save(B+'work_check/look/soles.png')
