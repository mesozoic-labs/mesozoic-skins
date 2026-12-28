import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
from draw_lib import *
b=Board(2300,1290,2); blue=(0,85,200); br=(120,72,20)
# ---- left foot from above, x to the right, animal's left up
K=2250.; v=b.view(210,960,K); FG=R['feet_on_the_ground']
tr=np.array(max(O['pads_left_foot_of_this_animal']['polygons'],key=lambda p:len(p['points']))['points']) if 'polygons' in O['pads_left_foot_of_this_animal'] else None
for q in FG['pads']['polygons']: v.fill(np.array(q['points'])/1000,(120,170,120),.45,(40,110,40),1.4)
P=[]
for d in('II','III','IV','I'):
    q=TF['toes'][d]; c=[np.array(m['centre'])[:2] for m in q]; P+=[capsule(c[i],c[i+1],q[i]['half_width'],q[i+1]['half_width']) for i in range(len(q)-2)]
    tip=np.array(CT[d])[:2]; j=c[-2]; u=(tip-j)/np.hypot(*(tip-j)); n=np.array([-u[1],u[0]]); w=.62*q[-2]['half_width']; v.fill(np.array([j+n*w,j+u*.6*np.hypot(*(tip-j))+n*w*.55,tip,j+u*.6*np.hypot(*(tip-j))-n*w*.55,j-n*w]),(90,80,70),.55,(40,35,30),1.3)
v.union(P,blue,.10,blue,1.8)
for d in('II','III','IV','I'):
    ks=[k for k in J if k.startswith('toe_'+d+'_') and k.endswith('_L')]; v.line([J[k][:2] for k in ks],br,2.6); v.dots([J[k][:2] for k in ks],(200,0,0),5)
    v.label(J[ks[-1]][0]+.012,J[ks[-1]][1],'toe '+d,18,anchor='lm')
m=R['limb_slices']['metatarsus']; r=tab(m,LC)[-1]; e=np.linspace(0,2*math.pi,60); v.line(np.c_[r['x']+np.where(np.cos(e)>=0,r['front'],r['rear'])*np.cos(e),r['y']+np.where(np.sin(e)>=0,r['outer'],r['inner'])*np.sin(e)],(150,150,150),1.6,True)
v.line([[-.06,0],[.46,0]],(0,130,0),1.2); v.label(.30,.006,'middle line of the animal',15,(0,110,0)); v.line([[0,-.01],[0,.38]],(0,130,0),1.2); v.label(.003,.372,'x 0: under the hip joints',15,(0,110,0)); c=R['masses']['centre_of_mass']['place_m']; v.line([[c[0],-.01],[c[0],.38]],(0,130,0),2.4); v.label(c[0]+.004,.385,'centre of mass',15,(0,110,0)); v.scale(.31,-.05,5,.02,lab='100 mm')
b.text(16,8,'Left foot from above, standing. Green: pads on the ground. Blue: flesh of the toes. Brown and red: bones and joints. Grey ring: lower end of the metatarsus',18)
# ---- left hand from the outside and from the front
KH=1480.
for ox,ax,t in((1420,0,'Left hand from the outside (x to the right)'),(2020,1,'Left hand from the front (animal\'s left to the right)')):
    a0=J['wrist_L'][ax]; w=b.view(ox,520,KH); f=lambda p:np.array([p[ax]-a0,p[2]-J['wrist_L'][2]]); P=[]
    for d in('I','II','III'):
        q=TF['fingers'][d]; c=[f(m_['centre']) for m_ in q]; hk='half_height' if ax==0 else 'half_width'; P+=[capsule([0,0],c[0],.04,q[0][hk])]+[capsule(c[i],c[i+1],q[i][hk],q[i+1][hk]) for i in range(len(q)-2)]
        tip=f(R['hands']['claws'][d]['tip_with_horn_xyz_m']); w.fill(claw(c[-2],tip,{'I':.066,'II':.053,'III':.034}[d]*(1 if ax==0 else .55)),(90,80,70),.55,(40,35,30),1.3)
        ks=[k for k in J if k.startswith('finger_'+d+'_') and k.endswith('_L')]; w.line([[0,0]]+[f(J[k]) for k in ks],br,2.4); w.dots([f(J[k]) for k in ks],(200,0,0),4.5); w.label(tip[0]+.01,tip[1]-.012,d,18)
    P.append(capsule(f(J['elbow_L']),[0,0],.06 if ax==0 else .05,.045)); w.union(P,blue,.12,blue,1.8); w.line([f(J['elbow_L']),[0,0]],br,4); w.dots([[0,0],f(J['elbow_L'])],(200,0,0),6); w.label(.05,.0,'wrist',15); w.label(f(J['elbow_L'])[0]+.07,f(J['elbow_L'])[1],'elbow',15); b.text(ox-210,60,t,17)
    w.scale(-.10,-.49,5,.02,lab='100 mm')
b.save(F+'figures/checked_feet_and_hands.png'); print('ok')
