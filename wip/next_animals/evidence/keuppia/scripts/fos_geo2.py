"""Second part of the geometry: fins, pose, web, relatives. Reads work_fossils/geo.json, writes work_fossils/geo2.json. mm, frame as in fos_geo."""
import sys,json; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import numpy as np
from fos_hyp import C,body_right
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
g=json.load(open(K+'work_fossils/geo.json')); G,O=g['G'],g['O']; pal=json.load(open(K+'work_fossils/pal/pal_woodward.json'))
R=lambda a,n=1: np.round(np.array(a,float),n).tolist()
H={}; Q={}
def rs(p,n):
    p=np.array(p,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(0,s[-1],n); return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])]
def area(p): p=np.array(p,float); p=np.r_[p,p[:1]]; return 0.5*abs(np.dot(p[:-1,0],p[1:,1])-np.dot(p[1:,0],p[:-1,1]))
# ---------- fins of Palaeoctopus: u along the root (0 rear, 1 front), v outward, both in mm
def norm(f,sign):
    f=np.array(f,float); f=f if f[0,0]<f[-1,0] else f[::-1]   # start at the rear end
    a,b=f[0],f[-1]; L=np.hypot(*(b-a)); t=(b-a)/L; n=np.array([-t[1],t[0]])*sign
    return L,np.c_[(f-a)@t,(f-a)@n],a,b
H['palaeoctopus_fins']={}
UV=[]
for n,s in (('fin_left',1),('fin_right',-1)):
    L,uv,a,b=norm(pal[n],s); tip=np.array(pal[n])[np.argmax(np.abs(np.array(pal[n])[:,1]))]; mid=(a+b)/2
    H['palaeoctopus_fins'][n]=dict(root_length=round(float(L),1),reach_from_root_line=round(float(uv[:,1].max()),1),mid_root_to_tip=round(float(np.hypot(*(tip-mid))),1),area_mm2=round(float(area(pal[n])),0),root_front=R(b),root_rear=R(a),tip=R(tip),root_from_mantle_tip=R([a[0]+62.2,b[0]+62.2]))
    UV.append((L,uv,mid,tip))
# three ways to scale: body breadth, tip-to-mouth length, cube root of length x breadth^2
Lk,Bk,Lp,Bp=128.0,62.6,62.2,42.8
ways=dict(by_breadth=Bk/Bp,by_length=Lk/Lp,by_body_size=(Lk*Bk**2/(Lp*Bp**2))**(1/3)); H['fin_scaling']={k:round(v,2) for k,v in ways.items()}
mroot=np.mean([u[0] for u in UV]); mlen=np.mean([H['palaeoctopus_fins'][n]['mid_root_to_tip'] for n in ('fin_left','fin_right')])
H['fin_scaled']={k:dict(root=round(float(mroot*v),1),length=round(float(mlen*v),1)) for k,v in ways.items()}
sc=1.5
shapes=[]
for (L,uv,mid,tip),n,s in zip(UV,('fin_left','fin_right'),(1,-1)):
    f=np.array(pal[n],float); f=f if f[0,0]<f[-1,0] else f[::-1]; i=int(np.argmax(np.abs(f[:,1]))); f=(f-mid)*[1,s]; shapes.append(np.r_[rs(f[:i+1],13),rs(f[i:],13)[1:]])
m=np.mean(shapes,0)*sc                       # rear end of the root -> tip -> front end; x forward, y outward, about the middle of the root
rootF,rootR=np.array([-102.5,20.2]),np.array([-122.0,13.2]); mr=(rootF+rootR)/2
u=np.linspace(0,1,25)[:,None]; base=(1-u)*m[0]+u*m[-1]; want=(1-u)*(rootR-mr)+u*(rootF-mr); fin=mr+m-base+want
Q['recommended_fin_left_top_view']=R(fin); it=int(np.argmax(fin[:,1])); H['fin_recommended']=dict(root_front=[-102.5,20.2,8.9],root_rear=[-122.0,13.2,5.6],root_length=round(float(np.hypot(*(rootF-rootR))),1),tip=R(fin[it]),length_mid_root_to_tip=round(float(np.hypot(*(fin[it]-mr))),1),span_over_both=round(float(2*fin[:,1].max()),1),area_mm2=round(float(area(fin)),0))
def width_at(q):
    y=mr[1]+(fin[it,1]-mr[1])*q; k=np.where((fin[:-1,1]-y)*(fin[1:,1]-y)<=0)[0]; x=[fin[i,0]+(y-fin[i,1])/(fin[i+1,1]-fin[i,1]+1e-9)*(fin[i+1,0]-fin[i,0]) for i in k]; return round(float(max(x)-min(x)),1)
H['fin_recommended']['width_along_x_at_share_of_length']={str(q):width_at(q) for q in (0.25,0.5,0.75,0.9)}
# elevation of the crust on the living mantle: arc from the back midline
st=np.array(G['stations'])
def arc_to_angle(x,arc):
    a=np.interp(x,st[:,0],st[:,2]); b=np.interp(x,st[:,0],st[:,3]); t=np.linspace(0,np.pi/2,400); y,z=a*np.sin(t),b*np.cos(t); s=np.r_[0,np.cumsum(np.hypot(np.diff(y),np.diff(z)))]
    if arc>s[-1]: return None
    y0,z0=np.interp(arc,s,y),np.interp(arc,s,z); return dict(half_width=round(float(a),1),half_height=round(float(b),1),quarter_girth=round(float(s[-1]),1),y=round(float(y0),1),z=round(float(z0),1),above_horizontal_deg=round(float(np.degrees(np.arctan2(z0,y0))),0))
H['crust_on_living_mantle']={k:arc_to_angle(x,a) for k,x,a in (('blade tip side',-122,3.0),('crust centre',-116.5,15.0),('crust outer edge',-115,18.4))}
# ---------- neutral pose: eight centrelines
phi=dict(I=22.5,II=67.5,III=112.5,IV=157.5); L=188.0; pose={}; r0=11.5
s=np.linspace(0,L,189); th=np.radians(np.interp(s,[0,20,60,120,188],[24,24,16,12,17])); dx=np.cos(th); dr=np.sin(th)
X=np.r_[0,np.cumsum((dx[1:]+dx[:-1])/2*np.diff(s))]; Rr=r0+np.r_[0,np.cumsum((dr[1:]+dr[:-1])/2*np.diff(s))]
for n,a in phi.items():
    for side,sg in (('left',1),('right',-1)):
        i=np.linspace(0,188,11).astype(int); pose[f'{n}_{side}']=R(np.c_[X[i],sg*Rr[i]*np.sin(np.radians(a)),Rr[i]*np.cos(np.radians(a))])
H['pose']=pose; H['pose_reach_x']=round(float(X[-1]),1); H['pose_tip_radius']=round(float(Rr[-1]),1)
# ---------- K. hyperbolaris: photo px -> mm, x forward from the rear end of the mantle, y to the animal's left (dorsal view)
from numpy.linalg import lstsq
src=np.array([(400,990),(1000,897),(668,1490)],float); dst=np.array([(385,1760),(602,1735),(490,1948)],float)
def simil(p):
    M=[];v=[]
    for (x,y),(X_,Y_) in zip(src,dst): M+=[[x,-y,1,0],[y,x,0,1]]; v+=[X_,Y_]
    a,b,c,d=lstsq(np.array(M),np.array(v),rcond=None)[0]; p=np.array(p,float); return np.c_[a*p[:,0]-b*p[:,1]+c,b*p[:,0]+a*p[:,1]+d],np.hypot(a,b)
s08=(1/6*25.4/72)/0.8; H['hyp_mm_per_px_at_x0.8']=round(s08,5); H['hyp_mm_per_px_at_x1.3']=round(s08*0.8/1.3,5)
hy=lambda p: R(np.c_[(1970-np.array(p,float)[:,1])*s08,(490-np.array(p,float)[:,0])*s08])
right=[(785,424),(830,450),(870,510),(905,600),(935,680),(955,770),(965,850),(975,950),(980,1050),(975,1150),(967,1200),(953,1333),(933,1467),(920,1587),(880,1667),(800,1780),(740,1850),(650,1920),(500,1970)]
left=[(480,1960),(380,1930),(300,1850),(250,1750),(200,1650),(187,1467),(173,1200),(160,933),(140,747),(160,533),(187,424)]
Q['keuppia_hyperbolaris_mantle']=hy(right+left)
ink=[(470,690),(430,760),(400,800),(350,810),(322,860),(312,960),(312,1080),(322,1170),(350,1250),(390,1310),(430,1350),(470,1358),(505,1330),(515,1270),(512,1180),(498,1080),(480,980),(455,900),(425,840),(405,800),(440,760),(475,695)]
Q['keuppia_hyperbolaris_ink_sac']=hy(ink)
sim=None
for k,p in dict(blade_left=C['blade_left_inner']+C['blade_left_outer'][::-1],blade_right=C['blade_right_inner']+C['blade_right_outer'][::-1],disc_left=C['disc_left'],disc_right=C['disc_right']).items():
    q,sim=simil(p); Q['keuppia_hyperbolaris_'+k]=hy(q)
H['hyp_closeup_similarity']=round(float(sim),4)
f=lambda a,b: round(float(np.hypot(a[0]-b[0],a[1]-b[1])*sim*s08),1)
H['hyp']=dict(mantle_length_rear_to_front_step=round(1546*s08,1),mantle_width=round(836*s08,1),ink_sac=[round(560*s08,1),round(205*s08,1)],blade_left_vertex_to_focus=f((655,1505),(400,990)),blade_right_vertex_to_focus=f((690,1475),(1000,897)),blade_left_vertex_to_disc_edge=f((655,1505),(300,1140)),blade_right_vertex_to_far_corner=f((690,1475),(1160,1120)),disc_left=dict(across=f((95,900),(530,930)),along=f((350,600),(330,1145)),focus_to_front=f((400,990),(330,598)),focus_to_side=f((400,990),(95,900))),disc_right=dict(across=f((890,830),(1260,760)),along=f((1140,545),(1060,1080)),focus_to_front=f((1000,897),(1110,548)),focus_to_side=f((1000,897),(1260,760))),disc_range_from_rear_end=[round(float(v),1) for v in (min(np.array(Q['keuppia_hyperbolaris_disc_left'])[:,0].min(),np.array(Q['keuppia_hyperbolaris_disc_right'])[:,0].min()),max(np.array(Q['keuppia_hyperbolaris_disc_left'])[:,0].max(),np.array(Q['keuppia_hyperbolaris_disc_right'])[:,0].max()))])
# ---------- Proteroctopus fin: x from the rear end of the mantle toward the arm base, y across
sP=10/101.; a,b=np.array([330,850.]),np.array([720,280.]); t=(b-a)/np.hypot(*(b-a)); n=np.array([t[1],-t[0]])
fin=[(200,535),(150,520),(115,510),(85,490),(65,500),(58,530),(65,560),(80,590),(100,620),(110,650),(118,680),(140,710),(180,760)]
p=(np.array(fin,float)-a); Q['proteroctopus_fin']=R(np.c_[p@t*sP,p@n*sP]); r0_,r1=np.array(fin[0],float),np.array(fin[-1],float); rt=(r1-r0_)/np.hypot(*(r1-r0_)); nn=np.array([-rt[1],rt[0]])
H['proteroctopus']=dict(mantle_rear_to_arm_base=round(float(np.hypot(*(b-a))*sP),1),fin_root=round(float(np.hypot(*(r1-r0_))*sP),1),fin_reach=round(float(np.abs((np.array(fin)-r0_)@nn).max()*sP),1),fin_area_mm2=round(area(fin)*sP*sP,0),root_from_rear_end=R(sorted([float((r0_-a)@t*sP),float((r1-a)@t*sP)])))
# ---------- Styletoctopus
sS=10/303.; H['styletoctopus']=dict(mm_per_px=round(sS,4),rear_stain_to_eyes=round((1325-690)*sS,1),stain_length=round((1325-950)*sS,1),stain_width=round(220*sS,1),ink_sac=[round(100*sS,1),round(62*sS,1)],stylet_length=round(88*sS,1),stylets_apart=[round(v*sS,1) for v in (120,168)])
# ---------- LI2011
sL=(300/25.4)*1.72; H['LI2011']={k:R([(b-a)/sL])[0] for k,(a,b) in dict(strip_y500=(500,622),sucker_side_y500=(362,500),strip_y700=(480,617),sucker_side_y700=(350,480),back_side_y700=(617,668),strip_y850=(490,645),back_side_y850=(645,700),right_arm_strip_y600=(1303,1435),right_arm_sucker_side_y600=(1185,1303)).items()}; H['LI2011']['px_per_mm']=round(sL,1)
json.dump(dict(H=H,Q=Q),open(K+'work_fossils/geo2.json','w'))
for k,v in H.items(): print(k,json.dumps(v)[:900])
for k in ('recommended_fin_left_top_view','proteroctopus_fin'): print(k,Q[k])
