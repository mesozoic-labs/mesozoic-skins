"""All computed geometry for fossils.json: digitised outlines in mm, living cross sections, volumes, arms, suckers, fins, pose.
Frame: origin = mouth (front of the buccal mass, centre of the arm crown), x to the arms, y to the animal's left, z to the back. mm."""
import sys,io,json,contextlib
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from fos_holo_mm import mm,dens,poly
    import fos_shell as SH
from fos_drawing import D,A
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
R=lambda a,n=1: np.round(np.array(a,float),n).tolist()
G={}
# ---------- outlines of the holotype
def thin(p,step=1.5):
    p=np.array(p,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=max(3,int(s[-1]/step)+1); t=np.linspace(0,s[-1],n); return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])]
O={}
b=poly('body'); tip=b[np.argmin(b[:,0])]
il,ir=poly('imprint_left'),poly('imprint_right')
bl=b[b[:,1]>tip[1]]; br=b[b[:,1]<=tip[1]]
def side(*parts):
    q=np.concatenate(parts); q=q[np.argsort(q[:,0])]; return q
L=side(bl,il); Rr=side(br,ir)
O['body_left_edge']=R(thin(L,3)); O['body_right_edge']=R(thin(Rr,3))
O['body']=R(np.r_[thin(L,3)[::-1],thin(Rr,3)])
for n,c in (('eye_left',1),('eye_right',1),('buccal_mass',1),('leaked_ink',1),('ink_duct',0),('ink_sac',1),('gill_left',1),('gill_right',1),('longmuscle_left',0),('longmuscle_right',0),('muscle_left',0),('muscle_right',0)): O[n]=R(thin(poly(n,bool(c)),0.8))
S=SH.S
def sh(p): p=np.array(p,float); return np.c_[-125.7+(1130-p[:,1])*S, 1.5+(1287-p[:,0])*S]
O['blade_left']=R(sh(SH.L_inner+SH.L_patch+SH.L_lower+SH.L_inner[:1]),2); O['blade_right']=R(sh(SH.R_inner+SH.R_patch+SH.R_lower+SH.R_inner[:1]),2)
O['crust_left_free_edge']=R(sh(SH.L_patch),2); O['crust_right_free_edge']=R(sh(SH.R_patch),2)
z=10/6.
Lin=[(295,540),(290,470),(300,425),(345,375),(380,335),(383,300),(368,240),(352,180),(330,112)]; Rin=[(1235,108),(1195,185),(1185,230),(1165,290),(1160,340),(1190,400),(1230,430),(1290,415),(1340,405),(1428,408)]
cl=[(x*z,y*z) for x,y in Lin]; cr=[(x*z,y*z) for x,y in Rin]
O['crust_left']=R(sh(SH.L_patch+cl+SH.L_patch[:1]),2); O['crust_right']=R(sh(cr[::1]+SH.R_patch[::-1]+cr[:1]),2)
def area(p): p=np.array(p); return 0.5*abs(np.dot(p[:-1,0],p[1:,1])-np.dot(p[1:,0],p[:-1,1]))
def feret(p):
    p=np.array(p); d=np.hypot(p[:,None,0]-p[None,:,0],p[:,None,1]-p[None,:,1]); i=np.unravel_index(d.argmax(),d.shape); u=(p[i[1]]-p[i[0]])/d.max(); v=np.array([-u[1],u[0]]); w=p@v; return d.max(),np.ptp(w),p[i[0]],p[i[1]]
G['shell']={}
for n in ('blade_left','blade_right','crust_left','crust_right'):
    p=O[n]; a=area(p); f=feret(p); q=np.array(p); G['shell'][n]=dict(area_mm2=round(a,1),longest=round(f[0],1),across=round(f[1],1),x=R([q[:,0].min(),q[:,0].max()]),y=R([q[:,1].min(),q[:,1].max()]),ends=[R(f[2]),R(f[3])])
bb=np.r_[np.array(O['blade_left']),np.array(O['blade_right'])]; G['shell']['pair_span_y']=round(float(np.ptp(bb[:,1])),1); G['shell']['gap_at_tips']=round(float(min(np.hypot(*(np.array(O['blade_left'])[:,None]-np.array(O['blade_right'])[None]).reshape(-1,2).T))),1)
# flattened widths
xs=[-127,-126,-124,-120,-116,-112,-108,-104,-100,-96,-92,-88,-84,-80,-76,-72,-68,-64,-60,-56,-52,-48,-44,-40,-36,-32,-28,-24,-20,-16,-12,-8]
fl=[]
for x in xs:
    yl=np.interp(x,L[:,0],L[:,1],left=np.nan,right=np.nan); yr=np.interp(x,Rr[:,0],Rr[:,1],left=np.nan,right=np.nan); fl.append([x,round(x-tip[0],1),round(float(yl),1),round(float(yr),1),round(float(yl-yr),1)])
G['flat']=fl; G['tip']=R(tip)
FX=np.array([-128.0]+[f[0] for f in fl]); FW=np.array([0]+[f[4] for f in fl]); 
G['flat_area_cm2']=round(float(np.trapezoid(FW,FX))/100,1)
# ---------- living cross sections: three cases
def ell_circ(a,b): h=((a-b)/(a+b))**2; return np.pi*(a+b)*(1+3*h/(10+np.sqrt(4-3*h)))
cases={'a_no_spreading':(1.0,0.85),'b_sagged':(0.79,0.85),'c_flat_tube':(None,0.85)}
G['cases']={}
for n,(k,hw) in cases.items():
    if k is None: k=2*62.6/ell_circ(0.5,0.5*hw)/62.6
    W=62.6*k; H=W*hw; half=FW*k/2; vol=np.trapezoid(np.pi*half*half*hw,FX)/1000
    G['cases'][n]=dict(factor_on_flat_width=round(k,3),height_over_width=hw,width=round(W,1),height=round(H,1),girth=round(float(ell_circ(W/2,H/2)),1),volume_tip_to_x_minus8_cm3=round(float(vol),0))
G['model_girth']=round(float(ell_circ(31.5,25)),1); G['flat_girth']=round(2*62.6,1)
# sagging sessile body: aspect 0.4 before burial
W0=62.6; g=ell_circ(W0/2,W0*0.4/2); G['sag_check']=dict(girth_if_height_over_width_0_4=round(float(g),1),width_at_height_085=round(float(g/ell_circ(0.5,0.425)),1))
# ---------- recommended living body
RS=[] ; hw=0.84
def flat(x): return np.interp(x,FX,FW)
sx=[-128,-127.5,-126.5,-125,-122,-118,-113,-106,-98,-88,-78,-68,-58,-48,-40,-32,-24,-15.6,-8,0]
def k_of(x): return float(np.interp(x,[-128,-60,-40,-24,-15.6,-8,0],[0.80,0.80,0.80,0.81,0.84,0.76,0.70]))
def h_of(x): return float(np.interp(x,[-128,-60,-40,-24,-15.6,-8,0],[0.84,0.84,0.85,0.86,0.86,0.92,0.98]))
for x in sx:
    if x==-128: w=0
    elif x<-126: w=25.5*np.sqrt(max(0,1-((x+112)/16.0)**2))*0+ np.interp(x,[-128,-127.5,-127,-126.5,-126],[0,11,16.5,20.5,23.3])*k_of(x)/0.8*0.8
    elif x==0: w=47*k_of(0)
    else: w=flat(x)*k_of(x)
    RS.append([x,round(x+128,1),round(w/2,1),round(w/2*h_of(x),1)])
G['stations']=RS
a=np.array(RS); V=np.trapezoid(np.pi*a[:,2]*a[:,3],a[:,0])/1000; G['body_volume_cm3']=round(float(V),1)
G['mantle_volume_cm3']=round(float(np.trapezoid(np.where(a[:,0]<=-36,np.pi*a[:,2]*a[:,3],0),a[:,0])/1000),1)
# ---------- arms
Larm=188.0; share=[0.0,0.05,0.1,0.15,0.25,0.35,0.45,0.55,0.65,0.75,0.85,0.95,1.0]
fd=np.array([0,20,30,40,50,60,70,80,90,100,110,120,130,140,150,160,170,180,188]); fw=np.array([9.4,9.2,9.0,8.8,8.4,7.6,7.0,6.3,5.6,5.0,4.6,4.3,4.0,3.6,3.2,2.8,2.2,1.5,0.5])
G['arm_flat_median']=dict(distance=list(range(20,191,10)),median=[8.6,8.5,8.5,8.4,7.6,7.0,6.3,5.5,4.8,4.5,4.2,4.1,3.6,3.3,2.9,2.3,1.6,0.8],mean=[8.6,8.5,8.4,8.2,7.8,7.1,6.5,5.6,4.8,4.6,4.2,3.9,3.4,3.1,2.8,2.4,1.7,0.8])
aw=lambda s: np.interp(s,fd,fw)
G['arm_width']=[[q,round(q*Larm,1),round(float(aw(q*Larm)),1),round(float(aw(q*Larm))*0.95,1)] for q in share]
s=np.linspace(0,Larm,400); G['one_arm_volume_cm3']=round(float(np.trapezoid(np.pi/4*aw(s)*aw(s)*0.95,s)/1000),2)
# ---------- suckers: pitch in one row as a share of arm width
def pitch(s): return aw(s)*np.interp(s,[0,20,40,50,60,70,188],[0.60,0.60,0.54,0.49,0.42,0.36,0.35])
def dia(s): return np.minimum(pitch(s)*np.interp(s,[0,20,35,48,70,90,188],[0.91,0.91,0.84,0.77,0.82,0.86,0.88]), 5.0)*np.interp(s,[0,8,14,20],[0.62,0.75,0.95,1.0])
P=[8.0]
while P[-1]<Larm-1.5:
    P.append(P[-1]+max(0.30,float(pitch(P[-1]))*(0.8 if P[-1]<14 else 1)))
G['sucker_count_per_row']=len(P); G['sucker_rows']=dict(first=[round(p,1) for p in P[:12]])
q=np.linspace(0.05,0.98,20); G['sucker_table']=[[round(float(v),3),round(float(v*Larm),1),round(float(aw(v*Larm)),1),round(float(dia(v*Larm)),2),round(float(pitch(v*Larm)),2),round(float(dia(v*Larm))*0.435,2),int(np.sum(np.array(P)<=v*Larm))] for v in q]
G['sucker_positions_row1']=[round(p,2) for p in P]; G['sucker_diameters_row1']=[round(float(dia(np.array(p))),2) for p in P]
json.dump(dict(G=G,O=O),open(K+'work_fossils/geo.json','w'))
if __name__=='__main__':
    for k,v in G.items():
        if k in('sucker_positions_row1','sucker_diameters_row1','arm_flat_median','flat'): continue
        print(k,v if not isinstance(v,list) else ''); 
        if isinstance(v,list): [print('   ',r) for r in v]
