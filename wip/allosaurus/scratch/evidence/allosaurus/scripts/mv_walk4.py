"""From the side-view solution (walk3.npz) to three dimensions: pelvis path, three hip axes, toe joints, tail, head.
Writes work_move/walk_table.json and a picture strip work_move/walk_strip.png"""
import numpy as np, json, sys
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
import mv_walk2 as M, mv_walk3 as M3
from PIL import Image, ImageDraw
W0=M3.W0; R=np.pi/180
z=np.load(W0+'walk3.npz',allow_pickle=False); P=json.loads(str(z['P'])); v=z['v']
w=M3.V(P); th,sh,me,ov=w.full(v); n=w.n; t=w.t
base,low=w.low(th,sh,me)
hz=w.hz; hx=w.hx           # pelvis middle, x runs on
D=P['D']; S=P['S']
Rx=lambda a:np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
Ry=lambda a:np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
Rz=lambda a:np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
# pelvis: turn about z (plus = to the left), x (plus = left side up), y (plus = front end down)
yaw =-P['yaw']*np.cos(2*np.pi*(t-.02))                       # left hip ahead when the left foot lands (t=0)
rollp=P['roll']*np.sin(2*np.pi*(t-(D-.5)/2+.04))             # left (standing) side high early in left single support: plus = left side up
pitch=P['pitch']*np.cos(4*np.pi*(t-(D-.5)/2-.02))            # front end lowest in the middle of double support
cy=np.interp(t,np.arange(400)/400,z['cy'])
# toe base sideways: on its line while standing; in the air a little outward past the standing leg
half=P['w']/2
u=np.clip((t-D)/(1-D),0,1); fy=half+.035*np.sin(np.pi*u)**2
psi=P.get('knee_out',8.)
# foot heading (toe III): out while standing, 1 deg more in the air
head=2.5+2*np.sin(np.pi*u)**2
bx=hx+P['L1']*np.sin(th*R)+P['L2']*np.sin(sh*R)+P['L3']*np.sin(me*R)
rows=[]; keep=[]
for i in range(n):
    Rp=Rz(yaw[i]*R)@Ry(pitch[i]*R)@Rx(rollp[i]*R)
    H=np.array([hx[i],cy[i],hz[i]])+Rp@np.array([0,P['yh'],0])
    T=np.array([bx[i],fy[i],base[i]])
    d=T-H; e=np.array([np.cos(psi*R),np.sin(psi*R),0.])
    nrm=np.cross(d,e); nrm/=np.linalg.norm(nrm)             # normal of the leg plane
    if nrm[1]<0: nrm=-nrm
    fwd=np.cross(nrm,np.array([0,0,1.])); fwd/=np.linalg.norm(fwd)   # level line inside the plane
    dn=np.cross(fwd,nrm); dn=dn if dn[2]<0 else -dn          # steepest line inside the plane, pointing down
    m=me[i]*R; A=T-P['L3']*(np.sin(m)*fwd+np.cos(m)*dn); q=A-H
    a,b=q@fwd,q@dn; dist=np.hypot(a,b); L1,L2=P['L1'],P['L2']; dd=min(dist,(L1+L2)*.9995)
    up=np.arccos((L1*L1+dd*dd-L2*L2)/(2*L1*dd)); k=np.arccos((L1*L1+L2*L2-dd*dd)/(2*L1*L2))
    aT=np.arctan2(a,b)+up; aS=aT-(np.pi-k)
    K=H+L1*(np.sin(aT)*fwd+np.cos(aT)*dn)
    # thigh frame: z up the thigh, y the knee axis, x forward
    zt=(H-K)/L1; yt=nrm; xt=np.cross(yt,zt); F=np.c_[xt,yt,zt]; G=Rp.T@F
    # G = Ry(-flex) Rx(abd') Rz(tw)  : for the left leg abduction (knee outward, +y) turns by +x ... sign solved below
    # Ry(f)Rx(a)Rz(c): third column = (sin f cos a, -sin a, cos f cos a)
    f=np.arctan2(G[0,2],G[2,2]); ab=-np.arcsin(np.clip(G[1,2],-1,1)); c=np.arctan2(G[1,0],G[1,1])
    # thigh points down = -third column: sideways part of the thigh direction = +sin a -> outward (left) when a>0
    rows.append(dict(t=t[i],hip_flex=-f/R,hip_abd=ab/R,hip_out=c/R,knee=180-k/R,ankle=(m-aS)/R,thigh=aT/R,shank=aS/R,meta=me[i],toe1=w.toe[0][i],toe2=w.toe[1][i],toe3=w.toe[2][i],
        toebase=90+me[i]+w.toe[0][i],hipz=H[2],base=base[i],low=low[i],bx=T[0]-hx[i],by=T[1],kneey=K[1],ankley=A[1],heading=head[i],yaw=yaw[i],roll=rollp[i],pitch=pitch[i],sway=cy[i],bob=hz[i],over=dist/(L1+L2)))
    keep.append((H,K,A,T))
keys=list(rows[0]); A_={k:np.array([r[k] for r in rows]) for k in keys}
if __name__=='__main__':
    print('  %  flex  abd  out |knee ankle toeb | toe1 toe2 toe3| meta | hipz base low |  bx    by  kneey ankley| yaw roll pitch sway')
    for i in range(0,n,5):
        r=rows[i]; print(f"{100*r['t']:3.0f} {r['hip_flex']:5.1f} {r['hip_abd']:4.1f} {r['hip_out']:4.1f} |{r['knee']:5.1f} {r['ankle']:5.1f} {r['toebase']:5.1f} |{r['toe1']:5.0f}{r['toe2']:5.0f}{r['toe3']:5.0f} |{r['meta']:5.1f} | {r['hipz']:.3f} {r['base']:.3f} {r['low']:.3f} | {r['bx']:5.2f} {r['by']:.3f} {r['kneey']:.3f} {r['ankley']:.3f} | {r['yaw']:4.1f} {r['roll']:4.1f} {r['pitch']:4.1f} {r['sway']:6.3f}")
    print({k:(round(float(A_[k].min()),2),round(float(A_[k].max()),2)) for k in ('hip_flex','hip_abd','hip_out','knee','ankle','toebase','kneey','over')})
    # picture: 10 frames, both legs
    im=Image.new('RGB',(2000,900),'white'); dr=ImageDraw.Draw(im); sc=190
    for f in range(10):
        i=f*n//20*2 if False else f*n//10
        ox=100+(f%5)*390; oy=430+(f//5)*440
        X=lambda p,ox=ox:(ox+100+sc*(p[0]),oy-sc*p[2])
        dr.line([(ox-80,oy),(ox+300,oy)],fill=(150,150,150))
        for late,col in ((.5,(150,170,220)),(0,(180,40,40))):
            j=(i-int(late*n))%n; H,K,A,T=keep[j]; x0=hx[j]
            pts=[X((q[0]-x0,0,q[2])) for q in (H,K,A,T)]
            dr.line(pts,fill=col,width=6)
            a=w.toe[:,j]*R; p=np.array([T[0]-x0,T[2]]); L=[p]
            for (l,h),aa in zip(w.seg,a):
                p=p+np.array([l*np.cos(aa)+h*np.sin(aa),h*np.cos(aa)-l*np.sin(aa)]); L.append(p)
            dr.line([X((q[0],0,q[1])) for q in L],fill=col,width=5)
        c=X((P['com'],0,P['hcom'])); dr.ellipse([c[0]-5,c[1]-5,c[0]+5,c[1]+5],outline=(0,0,0)); dr.text((ox-60,oy+6),f'{100*i//n} %',fill=(0,0,0))
    im.save(W0+'walk_strip.png')
    json.dump({'P':P,'rows':rows},open(W0+'walk_table.json','w'))
