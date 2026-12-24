"""Ground poses of Keuppia with the REAL body on them: the body line starts at the mouth and is bent at the joints of the pack.
Arm generator copied from scripts/mv_poses.py (function fl), with exact joint places. mm, degrees. Writes work_check/ground_poses.json and a picture."""
import sys, json, numpy as np
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/check')
from recon import hw,hh,aw,ah,M,B
from PIL import Image, ImageDraw
J=np.array([0,20.6,40.2,58.8,76.4,93.0,108.5,122.9,136.2,148.3,159.1,168.6,176.7,183.3,188.0]); L=np.diff(J); N=14
LIM=np.array([35,45,50,55,60,60,65,65,70,75,80,85,90,90],float)
T15=np.array([float(aw(min(s,188))) for s in J]); R0=11.5; NEUTRAL=24.0
ARMS=['I_left','II_left','III_left','IV_left','I_right','II_right','III_right','IV_right']; PHI={'I':22.5,'II':67.5,'III':112.5,'IV':157.5}
rad=np.radians
def sidey(a): return 1 if a.endswith('left') else -1
def frame(p): return np.array([np.cos(rad(p)),0,np.sin(rad(p))]),np.array([-np.sin(rad(p)),0,np.cos(rad(p))]),np.array([0,1.0,0])
def radial(a,p): f=rad(PHI[a.split('_')[0]]); _,u,l=frame(p); return np.cos(f)*u+sidey(a)*np.sin(f)*l
def neutral(a,p): return np.cos(rad(NEUTRAL))*frame(p)[0]+np.sin(rad(NEUTRAL))*radial(a,p)
def bends(D,first): d=np.vstack([first/np.linalg.norm(first),D]); return np.degrees(np.arccos(np.clip((d[:-1]*d[1:]).sum(1),-1,1)))
def arms_on_floor(z0,crown,spec,order=ARMS,lift=0.0):
    """lift: extra height under the arm for suckers that face down (share of the arm width)"""
    out={}; laid=[]; t=np.arange(0,14.01,0.25); rr=np.interp(t,np.arange(15),T15/2); c=np.array([0,0,z0],float)
    for a in order:
        hd=rad(np.array(spec[a][0],float)); pt=rad(np.array(spec[a][1],float)); b=c+R0*radial(a,crown); need=np.zeros(15)
        for it in range(14):
            pth=[b]
            for k in range(14):
                z1=max(pth[-1][2]+L[k]*np.sin(pt[k]),T15[k+1]/2*(1+lift),need[k+1]); dz=np.clip(z1-pth[-1][2],-0.97*L[k],0.9*L[k]); h=np.sqrt(L[k]**2-dz**2)
                pth.append(pth[-1]+np.array([np.cos(hd[k])*h,np.sin(hd[k])*h,dz]))
            pth=np.array(pth); q=np.array([np.interp(t,np.arange(15),pth[:,i]) for i in range(3)]).T; worst=0
            for (o,ro) in laid:
                d=np.hypot(q[:,None,0]-o[None,:,0],q[:,None,1]-o[None,:,1]); s2=rr[:,None]+ro[None]+0.4
                lack=np.where(d<s2,o[None,:,2]+np.sqrt(np.maximum(s2**2-d**2,0)),0).max(1)-q[:,2]
                for m in np.nonzero(lack>0.15)[0]:
                    if t[m]<1.5: continue
                    for k1 in (int(t[m]),min(int(t[m])+1,14)):
                        if k1>0: need[k1]=max(need[k1],pth[k1,2]+lack[m]); worst=max(worst,lack[m])
            if worst<0.15: break
        laid.append((q,rr)); D=np.diff(pth,axis=0)/L[:,None]; out[a]=(pth,bends(D,neutral(a,crown)))
    return {a:out[a] for a in ARMS}
def body(z0,crown,bend,step=1.0,height=1.0):
    """bend: {x of the joint: degrees by which the rest of the body turns down}. Returns stations: x_local, centre (x,z), back normal, half height, half width"""
    th=180.0+crown; p=np.array([0.0,z0]); rows=[]; keys=sorted(bend,reverse=True); x=0.0; k=0
    while x>=-128.001:
        while k<len(keys) and x<=keys[k]+1e-6: th+=bend[keys[k]]; k+=1
        n=np.array([np.cos(rad(th-90)),np.sin(rad(th-90))]); f=np.interp(x,[-128,-40,-24],[height,height,1.0])
        rows.append([x,p[0],p[1],n[0],n[1],float(hh(max(x,-128)))*f,float(hw(max(x,-128)))/np.sqrt(f),th]); p=p+step*np.array([np.cos(rad(th)),np.sin(rad(th))]); x-=step
    return np.array(rows)
def at(R,x): return np.array([np.interp(-x,-R[:,0],R[:,i]) for i in range(R.shape[1])])
def eyes(R): r=at(R,-15.6); return r[1]+8*r[3],r[2]+8*r[4]
def hits(R,A):
    """arms inside the body: for points of the arms beyond the second joint, distance to the nearest body section (ellipse) minus the arm radius; negative = overlap"""
    worst=(99,None)
    for a,(p,_) in A.items():
        t=np.arange(2,14.01,0.25); q=np.array([np.interp(t,np.arange(15),p[:,i]) for i in range(3)]).T; r=np.interp(t,np.arange(15),T15/2)
        for i in range(len(q)):
            for s in R[(R[:,0]<=-6)&(R[:,5]>0.5)][::2]:
                d=np.array([q[i,0]-s[1],q[i,2]-s[2]]); along=d@np.array([np.cos(rad(s[7])),np.sin(rad(s[7]))])
                if abs(along)>1.5: continue
                v=d@s[3:5]; y=q[i,1]; g=np.hypot(v/s[5],y/s[6]); rr=np.hypot(v,y)*(1-1/g) if g>0 else -s[5]
                if rr-r[i]<worst[0]: worst=(rr-r[i],(a,round(float(t[i]),2),int(s[0])))
    return worst
P0=M['recommendation']['poses']
FINAL={'rest_awake':dict(z0=44,crown=-70,bend={-8:45,-24:35,-40:30,-88:-20},height=0.9),
       'crawl':dict(z0=44,crown=-70,bend={-8:45,-24:27,-40:20,-88:-12},height=1.0),
       'rest_asleep':dict(z0=20,crown=-80,bend={-8:60,-24:35,-40:-7},height=1.0)}
def report(name):
    v=FINAL[name]; R=body(v['z0'],v['crown'],v['bend'],height=v['height'])
    A={n:(np.array(a['points'],float),np.array(a['bend_deg'],float)) for n,a in P0[name]['arms'].items()}
    e=eyes(R); up=np.abs(R[:,4]); low=R[:,2]-R[:,5]*up; top=R[:,2]+R[:,5]*up; h=hits(R,A)
    js=[0,-8,-24,-40,-60,-88,-113,-128]
    return R,A,dict(mouth_height_mm=v['z0'],crown_axis_slope_deg=v['crown'],body_bend_deg_at_x={str(k):b for k,b in v['bend'].items()},mantle_height_factor=v['height'],
        body_joint_places=[[x]+[round(float(c),1) for c in (at(R,x)[1],0.0,at(R,x)[2])] for x in js],eye_centres=[[round(float(e[0]),1),s*13.0,round(float(e[1]),1)] for s in (1,-1)],
        head_pitch_at_the_eyes_deg=round(float(at(R,-15.6)[7]-180),1),mantle_centre=[round(float(at(R,-88)[1]),1),0,round(float(at(R,-88)[2]),1)],lowest_point_of_the_body_mm=round(float(low.min()),1),
        lowest_at_x=float(R[low.argmin(),0]),highest_point_of_the_body_mm=round(float(top.max()),1),highest_at_x=float(R[top.argmax(),0]),smallest_gap_arm_to_body_mm=round(float(h[0]),1),gap_at=[h[1][0],h[1][1],h[1][2]])
COL={'I':(200,30,30),'II':(230,130,20),'III':(30,140,40),'IV':(40,90,200)}
def draw(name,R,A,S=4.0):
    W,H=1300,620; im=Image.new('RGB',(W*2,H),'white'); d=ImageDraw.Draw(im); v=FINAL[name]
    for k,(cy,title) in enumerate(((310,'from above, animal\'s left up, x to the right'),(500,'from its right side, x to the right, line = ground'))):
        cx=720+k*W; f=(lambda x,y,z:(cx+x*S,cy-y*S)) if k==0 else (lambda x,y,z:(cx+x*S,cy-z*S))
        if k: d.line([(k*W,cy),(k*W+W,cy)],fill=(120,120,120),width=2)
        d.text((10+k*W,8),name+', '+title,fill='black')
        def arms():
            for a,(p,_) in A.items():
                c=COL[a.split('_')[0]]; c=c if a.endswith('left') else tuple(min(255,int(x+0.45*(255-x))) for x in c)
                t=np.linspace(0,14,85); q=np.array([np.interp(t,np.arange(15),p[:,i]) for i in range(3)]).T; r=np.interp(t,np.arange(15),T15/2)
                for i in range(len(q)): X,Y=f(*q[i]); d.ellipse([X-r[i]*S,Y-r[i]*S,X+r[i]*S,Y+r[i]*S],fill=c)
        def bod():
            if k==0:
                u=[f(s[1],s[6],0) for s in R]; l=[f(s[1],-s[6],0) for s in R]
            else:
                u=[f(s[1]+s[3]*s[5],0,s[2]+s[4]*s[5]) for s in R]; l=[f(s[1]-s[3]*s[5],0,s[2]-s[4]*s[5]) for s in R]
            d.polygon(u+l[::-1],outline=(90,60,40),fill=(222,200,180) if k==0 else None); d.line(u,fill=(90,60,40),width=3); d.line(l,fill=(90,60,40),width=3)
            e=eyes(R)
            for s in (1,-1): X,Y=f(e[0],13*s,e[1]); d.ellipse([X-7.5*S,Y-7.5*S,X+7.5*S,Y+7.5*S],outline='black',width=3)
            for x in (0,-8,-24,-40,-60,-88,-113): r=at(R,x); X,Y=f(r[1],0,r[2]); d.ellipse([X-4,Y-4,X+4,Y+4],fill='black')
        arms(); bod()
    return im
if __name__=='__main__':
    out={}; ims=[]
    for n in FINAL:
        R,A,o=report(n); out[n]=o; ims.append(draw(n,R,A)); print(n,json.dumps(o))
    json.dump(out,open(B+'work_check/ground_poses.json','w'),indent=1)
    im=Image.new('RGB',(2600,620*3),'white'); [im.paste(x,(0,620*i)) for i,x in enumerate(ims)]; im.save(B+'work_check/ground_poses.png'); im.resize((1560,1116)).save(B+'work_check/ground_poses_small.png')
