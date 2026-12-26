"""Feeds the ready tables of evidence.json to the functions of the training model (read only, nothing is written there) and measures what comes out:
volume and areas with plain ellipses against the sections of the pack, joint angles and foot places of the flat legs, order of the stations."""
import sys, json, math; sys.dont_write_bytecode=True
sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack','/home/user/mesozoic-labs/stego']
from geo import *
import numpy as np
from examples.stegosaurus_stenops import axial, limbs
def mesh_volume(V,F):
    V=np.array(V); F=np.array(F); a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; return abs(float(np.einsum('ij,ij->i',a,np.cross(b,c)).sum()/6))
def main():
    E=evidence(); T=E['recommendation']['training_model_tables']; out={}
    rows=T['body']['rows']; body=[tuple(r[:4]) for r in rows]; x=[r[0] for r in body]; assert all(b>a for a,b in zip(x,x[1:])),'stations must rise'
    tab={k:[tuple(r[:4]) for r in rows if r[9]==k] for k in('TAIL','TRUNK','NECK')}; sk=[tuple(r) for r in T['skull']['rows']]; de=[tuple(r) for r in T['dentary']['rows']]
    for n,t in dict(SKULL=sk,DENTARY=de).items(): assert all(b[0]>a[0] for a,b in zip(t,t[1:])),n
    assert tab['TAIL'][-1][0]<tab['TRUNK'][0][0] and tab['TRUNK'][-1][0]<tab['NECK'][0][0]<sk[0][0]
    out['rows']={k:len(v) for k,v in tab.items()}|{'SKULL':len(sk),'DENTARY':len(de)}
    now=[s for s in axial.TAIL if s[0]<-1.30]+axial.TRUNK+[s for s in axial.NECK if 1.17<s[0]<1.685]+axial.SKULL
    v,f,_=axial._loft_surface(now,(0,0,0),span=(-3.73,1.996)); out['volume_now_m3']=round(mesh_volume(v,f),3)
    v,f,_=axial._loft_surface(tab['TAIL']+tab['TRUNK']+tab['NECK']+sk,(0,0,0)); out['volume_new_with_plain_ellipses_m3']=round(mesh_volume(v,f),3)
    v=np.array(v); out['new_box']={'x':[round(float(v[:,0].min()),3),round(float(v[:,0].max()),3)],'half_width':round(float(v[:,1].max()),3),'top':round(float(v[:,2].max()),3)}
    # volume of trunk, neck and tail from the true areas of the stations, and from ellipses with the same width and height
    A=np.array([r[7] for r in rows]); El=np.array([math.pi*r[1]*(r[3]-r[2])/2 for r in rows]); X=np.array(x); out['trunk_neck_tail_true_areas_m3']=round(float(np.trapezoid(A,X)),3); out['trunk_neck_tail_ellipses_m3']=round(float(np.trapezoid(El,X)),3)
    out['ellipse_area_against_true_area_percent']={r[0]:round(100*(e/a-1)) for r,e,a in zip(rows,El,A)}
    # two half superellipses: area
    def area(r):
        _,hw,b,t,w,nb,nt=r[:7]; g=np.linspace(0,1,400); half=lambda n,h: float(np.trapezoid(hw*np.clip(1-g**n,0,1)**(1/n),g)*h); return 2*(half(nb,w-b)+half(nt,t-w))
    S=np.array([area(r) for r in rows]); out['trunk_neck_tail_two_exponents_m3']=round(float(np.trapezoid(S,X)),3); out['two_exponents_worst_area_percent']=round(float(np.abs(100*(S/A-1)).max()),1)
    RH=np.array(E['recommendation']['body_stations']['relative_heights']); wo=[]
    for r in E['recommendation']['body_stations']['rows']: wo.append((float(np.abs(np.array(r['half_widths'])-r['half_width']*np.sqrt(np.clip(1-(2*RH-1)**2,0,1))).max()*1000),r['x']))
    out['plain_ellipse_worst_half_width_mm'],out['at_evidence_x']=round(max(wo)[0]),max(wo)[1]
    L=T['legs']
    for k,bend in(('fore',-1),('hind',1)):
        q=L[k]; z=q['joint'][2]; h=q['wrist_height' if k=='fore' else 'ankle_height']; dx=q['wrist_x_minus_shoulder_x' if k=='fore' else 'ankle_x_minus_hip_x']; a,b=limbs.link_angles(dx,z-h,q['lengths'],bend); l=q['lengths']
        out[k]={'inside_angle_deg':round(180-abs(math.degrees(a-b)),1),'middle_joint_ahead_of_the_upper_joint':round(l[0]*math.sin(a),3),'middle_joint_height':round(z-l[0]*math.cos(a),3),'foot_height_check':round(z-l[0]*math.cos(a)-l[1]*math.cos(b),4)}
        a,b=limbs.link_angles(0,z-h,q['lengths'],bend); out[k]['inside_angle_if_the_foot_stood_straight_below_deg']=round(180-abs(math.degrees(a-b)),1)
    print(json.dumps(out,indent=1)); json.dump(out,open(B+'work_check/part4/try_tables.json','w'),indent=1)
if __name__=='__main__': main()
