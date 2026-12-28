"""From the side-view solution (walk3.npz) to three dimensions, leg not flat: the foot keeps its own heading, the knee stays KNEE_Y (0.192 m, as in the standing pose) beside the middle plane of the PELVIS, so that it clears the pubic boot; that fixes how far it is turned out about the line hip-ankle.
Writes work_move/walk_table.json (100 rows), walk_strip.png (side) and walk_front.png (front view)."""
import numpy as np, json, sys
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
import mv_walk2 as M, mv_walk3 as M3
from PIL import Image, ImageDraw
W0=M3.W0; R=np.pi/180
z=np.load(W0+'walk3.npz',allow_pickle=False); P=json.loads(str(z['P'])); v=z['v']
w=M3.V(P); th,sh,me,ov=w.full(v); n=w.n; t=w.t; base,low=w.low(th,sh,me); hz=w.hz; hx=w.hx; D=P['D']; S=P['S']
Rx=lambda a:np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
Ry=lambda a:np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
Rz=lambda a:np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
yaw =-P['yaw']*np.cos(2*np.pi*(t-.02)); rollp=P['roll']*np.sin(2*np.pi*(t-(D-.5)/2+.04)); pitch=P['pitch']*np.cos(4*np.pi*(t-(D-.5)/2-.02))
cy=np.interp(t,np.arange(400)/400,z['cy']); half=P['w']/2; u=np.clip((t-D)/(1-D),0,1)
fy=half+P.get('aside',.07)*np.sin(np.pi*u)**2; psi_=P.get('knee_out',14.)-P.get('knee_in_air',5.)*np.sin(np.pi*u)**2; foot=2.5+2*np.sin(np.pi*u)**2
bx=hx+P['L1']*np.sin(th*R)+P['L2']*np.sin(sh*R)+P['L3']*np.sin(me*R)
rows=[]; keep=[]; KNEE_Y=P.get('knee_y',.192)
def euler(G):
    """G = Ry(-f) Rx(-a) Rz(c) for the LEFT leg: f = lower end forward, a = lower end out, c = front turned out"""
    return -np.arctan2(G[0,2],G[2,2])/R, np.arcsin(np.clip(G[1,2],-1,1))*-1/R, np.arctan2(G[1,0],G[1,1])/R
for i in range(n):
    Rp=Rz(yaw[i]*R)@Ry(pitch[i]*R)@Rx(rollp[i]*R); H=np.array([hx[i],cy[i],hz[i]])+Rp@np.array([0,P['yh'],0]); T=np.array([bx[i],fy[i],base[i]])
    # metatarsus in the upright plane of the foot heading
    hd=foot[i]*R; fm=np.array([np.cos(hd),np.sin(hd),0]); m=me[i]*R; zm=np.array([-np.sin(m)*fm[0],-np.sin(m)*fm[1],np.cos(m)]) # up the metatarsus
    A=T+P['L3']*zm; ym=np.array([-np.sin(hd),np.cos(hd),0]); Fm=np.c_[np.cross(ym,zm),ym,zm]
    psi=psi_[i]; d=A-H; L1,L2=P['L1'],P['L2']; dist=np.linalg.norm(d); dd=min(dist,(L1+L2)*.9995); a_=d/dist
    ca=(L1*L1+dd*dd-L2*L2)/(2*L1*dd); C0=np.array([hx[i],cy[i],hz[i]])
    def knee(ps):
        e=np.array([np.cos(ps*R),np.sin(ps*R),0.]); q=e-(e@a_)*a_; q/=np.linalg.norm(q); return H+L1*(ca*a_+np.sqrt(max(0,1-ca*ca))*q)
    lo,hi=-20.,60.
    for _ in range(50):
        mi=(lo+hi)/2
        if (Rp.T@(knee(mi)-C0))[1]<KNEE_Y+.02*np.sin(np.pi*u[i])**2: lo=mi
        else: hi=mi
    psi=(lo+hi)/2; K=knee(psi); KP=Rp.T@(K-C0)
    k=np.arccos(np.clip((H-K)@(A-K)/(np.linalg.norm(H-K)*np.linalg.norm(A-K)),-1,1))
    hinge=np.cross(K-H,A-K); hinge/=np.linalg.norm(hinge); hinge=hinge if hinge[1]>0 else -hinge
    def frame(top,bot):
        zz=(top-bot)/np.linalg.norm(top-bot); return np.c_[np.cross(hinge,zz),hinge,zz]
    Ft,Fs=frame(H,K),frame(K,A); f,a,c=euler(Rp.T@Ft); G=Fs.T@Fm; an=np.arctan2(-G[0,2],G[2,2])/R; ar=-np.arcsin(np.clip(G[1,2],-1,1))/R; at=np.arctan2(G[1,0],G[1,1])/R
    g=lambda top,bot:np.degrees(np.arctan2(bot[0]-top[0],top[2]-bot[2])); o=lambda top,bot:np.degrees(np.arctan2(bot[1]-top[1],top[2]-bot[2]))
    rows.append(dict(t=t[i],hip_flex=f,hip_abd=a,hip_out=c,knee=180-k/R,ankle=an,ankle_tilt=ar,ankle_twist=at,thigh=g(H,K),shank=g(K,A),meta=me[i],thigh_front=o(H,K),shank_front=o(K,A),toe1=w.toe[0][i],toe2=w.toe[1][i],toe3=w.toe[2][i],toebase=90+me[i]+w.toe[0][i],
        hipz=H[2],hipy=H[1],base=base[i],low=low[i],bx=T[0]-hx[i],by=T[1],kneex=K[0]-hx[i],kneey=K[1],kneez=K[2],anklex=A[0]-hx[i],ankley=A[1],anklez=A[2],heading=foot[i],yaw=yaw[i],roll=rollp[i],pitch=pitch[i],sway=cy[i],bob=hz[i],over=dist/(L1+L2),psi=psi,kpx=KP[0],kpy=KP[1],kpz=KP[2]))
    keep.append((H,K,A,T))
def pose(H,K,A,T,foot_out,Rp=np.eye(3)):
    """the same angles for a given standing leg"""
    hinge=np.cross(K-H,A-K); hinge/=np.linalg.norm(hinge); hinge=hinge if hinge[1]>0 else -hinge
    fr=lambda a,b:(lambda zz:np.c_[np.cross(hinge,zz),hinge,zz])((a-b)/np.linalg.norm(a-b))
    zm=(A-T)/np.linalg.norm(A-T); y0=np.array([-np.sin(foot_out*R),np.cos(foot_out*R),0]); xm=np.cross(y0,zm); xm/=np.linalg.norm(xm); ym=np.cross(zm,xm); G=fr(K,A).T@np.c_[xm,ym,zm]
    k=np.degrees(np.arccos((H-K)@(A-K)/np.linalg.norm(H-K)/np.linalg.norm(A-K)))
    return dict(hip=[round(float(q),1) for q in euler(Rp.T@fr(H,K))],knee=round(180-k,1),ankle=[round(float(q),1) for q in (np.arctan2(-G[0,2],G[2,2])/R,-np.arcsin(G[1,2])/R,np.arctan2(G[1,0],G[1,1])/R)])
keys=list(rows[0]); A_={k:np.array([r[k] for r in rows]) for k in keys}
if __name__=='__main__':
    print('  %  flex  abd  out |knee ankle tilt twist toeb | toe1 toe2 toe3| meta | hipz base low |  bx    by  kneey ankley| yaw roll pitch sway psi')
    for i in range(0,n,5):
        r=rows[i]; print(f"{100*r['t']:3.0f} {r['hip_flex']:5.1f} {r['hip_abd']:4.1f} {r['hip_out']:4.1f} |{r['knee']:5.1f} {r['ankle']:5.1f} {r['ankle_tilt']:4.1f} {r['ankle_twist']:5.1f} {r['toebase']:5.1f} |{r['toe1']:5.0f}{r['toe2']:5.0f}{r['toe3']:5.0f} |{r['meta']:5.1f} | {r['hipz']:.3f} {r['base']:.3f} {r['low']:.3f} | {r['bx']:5.2f} {r['by']:.3f} {r['kneey']:.3f} {r['ankley']:.3f} | {r['yaw']:4.1f} {r['roll']:4.1f} {r['pitch']:4.1f} {r['sway']:6.3f} {r['psi']:5.1f}")
    print({k:(round(float(A_[k].min()),3),round(float(A_[k].max()),3)) for k in ('hip_flex','hip_abd','hip_out','knee','ankle','ankle_tilt','ankle_twist','toebase','kneey','ankley','psi','kpx','kpy','kpz','thigh_front','shank_front','over')})
    print('standing leg of skeleton.json:',pose(np.array([0,.12,1.703]),np.array([.282,.192,1.099]),np.array([-.030,.190,.431]),np.array([.052,.190,.075]),0.))
    im=Image.new('RGB',(2000,900),'white'); dr=ImageDraw.Draw(im); sc=190; fr=Image.new('RGB',(2000,900),'white'); df=ImageDraw.Draw(fr); sf=220
    for f in range(10):
        i=f*n//10; ox=100+(f%5)*390; oy=430+(f//5)*440; X=lambda p,ox=ox,oy=oy:(ox+100+sc*(p[0]),oy-sc*p[2]); F=lambda p,ox=ox,oy=oy:(ox+90-sf*p[1],oy-sf*p[2]) # front view: the animal's left on the right side of the picture would be -; here its left is drawn at the left
        dr.line([(ox-80,oy),(ox+300,oy)],fill=(150,150,150)); df.line([(ox-60,oy),(ox+240,oy)],fill=(150,150,150)); df.line([(ox+90,oy),(ox+90,oy-400)],fill=(220,220,220))
        for late,s,col in ((.5,-1,(150,170,220)),(0,1,(180,40,40))):
            j=(i-int(late*n))%n; H,K,A,T=keep[j]; x0=hx[j]; pts=[X((q[0]-x0,0,q[2])) for q in (H,K,A,T)]; dr.line(pts,fill=col,width=6)
            a=w.toe[:,j]*R; p=np.array([T[0]-x0,T[2]]); L=[p]
            for (l,h),aa in zip(w.seg,a): p=p+np.array([l*np.cos(aa)+h*np.sin(aa),h*np.cos(aa)-l*np.sin(aa)]); L.append(p)
            dr.line([X((q[0],0,q[1])) for q in L],fill=col,width=5)
            sw=0; df.line([F((0,s*q[1]+sw,q[2])) for q in (H,K,A,T)],fill=col,width=6); df.line([F((0,s*(T[1]-.12),max(T[2]-.06,0.01))),F((0,s*(T[1]+.12),max(T[2]-.06,0.01)))],fill=col,width=4)
        c=X((P['com'],0,P['hcom'])); dr.ellipse([c[0]-5,c[1]-5,c[0]+5,c[1]+5],outline=(0,0,0)); dr.text((ox-60,oy+6),f'{100*i//n} %',fill=(0,0,0)); df.text((ox-60,oy+6),f'{100*i//n} %  (front view, its left leg red)',fill=(0,0,0))
    im.save(W0+'walk_strip.png'); fr.save(W0+'walk_front.png'); json.dump({'P':P,'rows':rows},open(W0+'walk_table.json','w'))
