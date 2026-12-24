# recommended folds as lines in the pose of the bone part (x from the hip joint, z from the ground, metres), drawn over the skin regions
import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.interpolate import PchipInterpolator
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
F={ # name: (points, depth mm, width of the hollow mm, note)
 '01_flank_fold_before_the_thigh':([(.405,1.43),(.385,1.30),(.350,1.16),(.318,1.03),(.285,.925)],(20,30),(25,45),'the longest and deepest fold of the body; runs into the web of skin before the knee; opens when the leg goes back, closes when it comes forward'),
 '02_behind_the_upper_arm_front':([(1.105,1.21),(1.118,1.08),(1.112,.95),(1.095,.83)],(10,15),(15,30),'from half height of the trunk down to the armpit'),
 '03_behind_the_upper_arm_rear':([(1.020,1.13),(1.035,1.02),(1.030,.92),(1.015,.84)],(8,12),(15,30),'80 mm behind the first'),
 '04_above_the_forearm':([(1.050,.468),(1.110,.452),(1.180,.450),(1.262,.470)],(8,12),(12,20),'level, across the outer side below the elbow'),
 '05_foot_of_the_neck_rear':([(1.665,1.235),(1.640,1.11),(1.600,.97),(1.565,.86)],(10,15),(20,40),'deeper on the side to which the neck bends'),
 '06_foot_of_the_neck_front':([(1.815,1.165),(1.795,1.06),(1.765,.96),(1.735,.895)],(6,10),(20,35),'only half as deep as the rear one; may be left out when the neck is straight'),
 '07_between_thigh_and_tail':([(-.335,1.36),(-.315,1.24),(-.275,1.12),(-.235,1.02)],(12,20),(20,40),'where the tail muscle passes behind the thigh'),
 '08_behind_the_knee_a':([(-.095,.765),(-.045,.752),(.005,.752)],(7,13),(10,18),'three short folds round the back of the knee, 34-60 mm apart'),
 '09_behind_the_knee_b':([(-.092,.715),(-.045,.700),(.000,.698)],(7,13),(10,18),'see 08'),
 '10_behind_the_knee_c':([(-.088,.665),(-.045,.650),(-.005,.648)],(7,13),(10,18),'see 08'),
 '11_bend_of_the_elbow_a':([(1.285,.600),(1.225,.588),(1.170,.592)],(7,13),(8,15),'front of the elbow, three short folds 27-54 mm apart'),
 '12_bend_of_the_elbow_b':([(1.272,.560),(1.215,.548),(1.160,.552)],(7,13),(8,15),'see 11'),
 '13_bend_of_the_elbow_c':([(1.265,.522),(1.215,.510),(1.165,.512)],(7,13),(8,15),'see 11'),
 '14_ankle_ring_a':([(.048,.300),(-.020,.286),(-.110,.292)],(3,7),(6,12),'rings of the ankle: strongest in front, 17-30 mm apart, four to six in all'),
 '15_ankle_ring_b':([(.044,.270),(-.020,.257),(-.112,.262)],(3,7),(6,12),'see 14'),
 '16_ankle_ring_c':([(.045,.242),(-.020,.228),(-.118,.234)],(3,7),(6,12),'see 14'),
 '17_ankle_ring_d':([(.056,.212),(-.015,.200),(-.128,.205)],(3,7),(6,12),'see 14'),
 '18_wrist_ring_a':([(1.255,.215),(1.200,.206),(1.128,.212)],(3,6),(6,10),'rings of the wrist, three or four in all, 17-30 mm apart'),
 '19_wrist_ring_b':([(1.258,.188),(1.200,.179),(1.124,.184)],(3,6),(6,10),'see 18'),
}
T=[(-.42+(-.056*i),None) for i in range(9)]
R=json.load(open(D+'work_surface/regions.json')); k=760.; x0,x1,z0,z1=-1.05,2.9,-.03,2.0; f=ImageFont.load_default(20); im=Image.new('RGB',(int((x1-x0)*k),int((z1-z0)*k)),(246,246,246)); d=ImageDraw.Draw(im); q=lambda P:[((x-x0)*k,(z1-z)*k) for x,z in P]
for i,v in R.items():
    if len(v['points'])>2: d.polygon(q([(a/1000,b/1000) for a,b in v['points']]),fill=(226,218,206),outline=(196,186,172))
out={}
def line(P,n=24): P=np.array(P,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; u=np.linspace(0,t[-1],n); return np.c_[PchipInterpolator(t,P[:,0])(u),PchipInterpolator(t,P[:,1])(u)],t[-1]
for n,(P,dep,wid,note) in F.items():
    L,l=line(P); out['fold_'+n]=dict(points=[[round(1000*a),round(1000*b)] for a,b in L],length_mm=round(1000*l),depth_mm=dep,hollow_width_mm=wid,note=note)
    d.line(q(L),fill=(150,30,20),width=max(2,int(np.mean(dep)*.35))); a=q(L)[0]; d.text((a[0]+6,a[1]-22),n[:2],fill='black',font=f)
# rings of the tail root (lower half only) and half rings of the under side of the neck: drawn as sets
b28=np.array(R['28']['points'],float)/1000; b31=np.array(R['31']['points'],float)/1000; b8=np.array(R['8']['points'],float)/1000
def span(P,x):
    z=[]; 
    for (a,b),(c,e) in zip(P,np.roll(P,-1,0)):
        if (a-x)*(c-x)<0: z.append(b+(e-b)*(x-a)/(c-a))
    return (min(z),max(z)) if len(z)>1 else None
sets={'tail_root_rings':[],'neck_half_rings':[]}
x=-.42
while x>-.92:
    s=span(b28,x); u=span(b31,x)
    if s and u: lo=u[0]; hi=lo+.62*(s[1]-lo); L=[(x+.012*np.sin(t*np.pi),lo+(hi-lo)*t) for t in np.linspace(0,1,12)]; sets['tail_root_rings'].append(L); d.line(q(L),fill=(150,30,20),width=2)
    x-=.055
x=1.80
while x<2.40:
    s=span(b8,x)
    if s: L=[(x-.034*t,s[0]+(s[1]-s[0])*1.25*t) for t in np.linspace(0,1,10)]; sets['neck_half_rings'].append(L); d.line(q(L),fill=(150,30,20),width=2)
    x+=.048
for n,S in sets.items(): out['set_'+n]=[[[round(1000*a),round(1000*b)] for a,b in L] for L in S]; print(n,len(S))
json.dump(out,open(D+'work_surface/folds.json','w')); im.save(D+'figures/plan_folds_NHMUK_R36730.png'); print(im.size,{n:v['length_mm'] for n,v in out.items() if n.startswith('fold')})
