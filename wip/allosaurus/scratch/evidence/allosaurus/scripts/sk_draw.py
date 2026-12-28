# side, top and front view of the recommended animal drawn ONLY from the tables in skeleton.json
import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
EV='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
r=json.load(open(EV+'skeleton.json'))['recommendation']; S=330; M=60
FLESH,BONE,JOINT,STAT,LEG=(226,214,196),(120,90,50),(190,40,30),(150,170,200),(204,186,160)
xs0,xs1=-5.1,3.0
def canvas(w,h): im=Image.new('RGB',(int(w*S)+2*M,int(h*S)+2*M),(255,255,255)); return im,ImageDraw.Draw(im)
st=r['body_stations']; nk=r['neck_slices']['slices']; J={(j['name']):j for j in r['joints']}; sp=r['spine_centres']['points']; bp=r['bony_points']['points']; ls=r['limb_slices']; mn=r['main_numbers']
def dot(d,p,c=JOINT,s=4): d.ellipse([p[0]-s,p[1]-s,p[0]+s,p[1]+s],fill=c)
def limb(d,P,name,view):
    q=ls[name]['slices']
    if view=='side': a=[P(k['front_point'][0],k['front_point'][2]) for k in q]; b=[P(k['rear_point'][0],k['rear_point'][2]) for k in q]
    elif view=='front': a=[P(k['outer_y'],k['centre'][2]) for k in q]; b=[P(k['inner_y'],k['centre'][2]) for k in q]
    else: a=[P(k['centre'][0],k['outer_y']) for k in q]; b=[P(k['centre'][0],k['inner_y']) for k in q]
    d.polygon(a+b[::-1],fill=LEG,outline=(150,130,100))
    for u,v in zip(a,b): d.line([u,v],fill=STAT)
def chain(d,P,ks,pts):
    for t,seq in pts.items():
        if t in('note','status','reason','palm'): continue
        L=[P(*ks(k['centre'])) for k in seq]; d.line(L,fill=BONE,width=3); [dot(d,p,s=3) for p in L]
def rng(): return range(0,1)
# head of head.json (another researcher), set on the first neck joint with recommendation.head_placement: thin green lines, only to check that both parts meet
from math import sin,cos,radians
hp_=r['head_placement']; hd=json.load(open(EV+'head.json'))['outlines']; ga=radians(hp_['snout_down_deg']); bx,_,bz=hp_['joint_ball_in_head_frame_mm']; ox,_,oz=hp_['joint_ball_here']
def head(x,z): u,w=(x-bx)/1000,(z-bz)/1000; return ox+u*cos(ga)+w*sin(ga),oz-u*sin(ga)+w*cos(ga)
GREEN=(40,130,70)
def headside(d,P):
    for n,k in(('side_USNM4734_skull',1),('side_USNM4734_orbit',1),('side_USNM4734_naris',1),('side_USNM4734_antorbital_fenestra',1),('side_DINO2560_jaw_shut',.81)):
        L=[P(*head(p[0]*k,p[1]*k)) for p in hd[n]['points']]; d.line(L+L[:1],fill=GREEN,width=2)
# --- side
im,d=canvas(xs1-xs0,2.5); P=lambda x,z:(M+(x-xs0)*S,M+(2.42-z)*S)
top=[P(k['x'],k['top']) for k in st]; bot=[P(k['x'],k['bottom']) for k in st]; nt=[P(k['top_point'][0],k['top_point'][2]) for k in nk]; nb=[P(k['bottom_point'][0],k['bottom_point'][2]) for k in nk]
d.polygon(nt+top+bot[::-1]+nb[::-1],fill=FLESH,outline=(110,100,80))
for a,b in zip(top+nt,bot+nb): d.line([a,b],fill=STAT)
for n in('thigh','shank','metatarsus','upper_arm','forearm'): limb(d,P,n,'side')
for k in('toes','fingers'): chain(d,P,lambda c:(c[0],c[2]),ls[k])
for n,L in r['ribs']['lines'].items(): d.line([P(p[0],p[2]) for p in L],fill=(170,140,90),width=2)
L=[P(k['centre'][0],k['centre'][2]) for k in sp]; d.line(L,fill=BONE,width=4); [dot(d,p,BONE,2) for p in L]
for s in r['spine_joints']: dot(d,P(s['position'][0],s['position'][2]))
for a,b in(('hip','knee'),('knee','ankle'),('ankle','base of toe III (middle)'),('shoulder','elbow'),('elbow','wrist')): d.line([P(J[a]['position'][0],J[a]['position'][2]),P(J[b]['position'][0],J[b]['position'][2])],fill=BONE,width=4)
for j in r['joints']: dot(d,P(j['position'][0],j['position'][2]),s=3)
for b in bp: x,z=P(b['position'][0],b['position'][2]); d.line([x-3,z,x+3,z],fill=(30,90,160)); d.line([x,z-3,x,z+3],fill=(30,90,160))
B={b['name']:b['position'] for b in bp}; g=lambda n:P(B[n][0],B[n][2])
for o in r['placed_outlines_side']['outlines'].values(): L=[P(*p) for p in o['points']]; d.line(L+L[:1],fill=(30,90,160),width=2)
s=P(mn['snout_tip'][0],mn['snout_tip'][2]); k=[q for q in r['spine_joints'] if q['name']=='skull on neck'][0]['position']; d.line([P(k[0],k[2]),s],fill=(120,120,120),width=2)
d.line([P(xs0,0),P(xs1,0)],fill=(90,90,90),width=2)
for x in range(-5,4): d.line([P(x,0),P(x,-.03)],fill=(0,0,0),width=2); d.text((P(x,0)[0]-6,P(x,0)[1]+12),'%d m'%x,fill=(0,0,0))
headside(d,P); im.save(EV+'figures/own_recommended_USNM4734_side.png'); print(im.size)
# --- top
im,d=canvas(xs1-xs0,1.0); P=lambda x,y:(M+(x-xs0)*S,M+(.5-y)*S)
a=[P(k['centre'][0],k['half_width']) for k in nk]+[P(k['x'],k['half_width']) for k in st]; b=[P(k['centre'][0],-k['half_width']) for k in nk]+[P(k['x'],-k['half_width']) for k in st]
mir=lambda f:(lambda x,y:f(x,-y))
for Q in(P,mir(P)):
    for n in('thigh','shank','metatarsus','upper_arm','forearm'): limb(d,Q,n,'top')
d.polygon(a+b[::-1],fill=FLESH,outline=(110,100,80))
for u,v in zip(a,b): d.line([u,v],fill=STAT)
for Q in(P,mir(P)):
    q=ls['thigh']['slices']; d.line([Q(k['centre'][0],k['outer_y']) for k in q],fill=(150,130,100),width=2)
    for k in('toes','fingers'): chain(d,Q,lambda c:(c[0],c[1]),ls[k])
    for n,L in r['ribs']['lines'].items(): d.line([Q(p[0],p[1]) for p in L],fill=(170,140,90),width=2)
    for j in r['joints']: dot(d,Q(j['position'][0],j['position'][1]),s=3)
    for q in bp:
        x,y=Q(q['position'][0],q['position'][1]); d.line([x-3,y,x+3,y],fill=(30,90,160)); d.line([x,y-3,x,y+3],fill=(30,90,160))
d.line([P(xs0,0),P(xs1,0)],fill=(180,180,180))
for x in range(-5,4): d.text((P(x,-.5)[0]-6,P(x,-.5)[1]+12),'%d m'%x,fill=(0,0,0)); d.line([P(x,-.5),P(x,-.53)],fill=(0,0,0),width=2)
L=[P(*(head(p[0]*677/738,90)[0],p[1]*677/738000)) for p in hd['top_Madsen_composite']['points']]; d.line(L+L[:1],fill=GREEN,width=2); im.save(EV+'figures/own_recommended_USNM4734_top.png'); print(im.size)
# --- front
im,d=canvas(1.2,2.5); S2=S; P=lambda y,z:(M+(.6+y)*S,M+(2.42-z)*S)
def ell(k,c,o): x0,z0=P(-k['half_width'],k['top']); x1,z1=P(k['half_width'],k['bottom']); d.ellipse([x0,z0,x1,z1],fill=c,outline=o)
for k in st[::-1]:
    if k['x']>-1.6: ell(k,None,(200,190,170))
mirf=lambda f:(lambda y,z:f(-y,z))
for Q in(P,mirf(P)):
    for n in('thigh','shank','metatarsus'): limb(d,Q,n,'front')
for x in(.40,.76,1.0,1.24,1.42): ell([k for k in st if k['x']==x][0],None,(110,100,80))
for Q in(P,mirf(P)):
    for n in('upper_arm','forearm'): limb(d,Q,n,'front')
    for k in('toes','fingers'): chain(d,Q,lambda c:(c[1],c[2]),ls[k])
    for n,L in r['ribs']['lines'].items():
        if int(n)%2: d.line([Q(p[1],p[2]) for p in L],fill=(170,140,90),width=2)
    for u,v in(('hip','knee'),('knee','ankle'),('ankle','base of toe III (middle)'),('shoulder','elbow'),('elbow','wrist')): d.line([Q(*J[u]['position'][1:]),Q(*J[v]['position'][1:])],fill=BONE,width=4)
    for j in r['joints']: dot(d,Q(*j['position'][1:]),s=3)
    for q in bp: x,y=Q(*q['position'][1:]); d.line([x-3,y,x+3,y],fill=(30,90,160)); d.line([x,y-3,x,y+3],fill=(30,90,160))
for k in nk: x0,z0=P(-k['half_width'],k['top_point'][2]); x1,z1=P(k['half_width'],k['bottom_point'][2]); d.ellipse([x0,z0,x1,z1],outline=(150,130,100))
d.line([P(-.6,0),P(.6,0)],fill=(90,90,90),width=2)
for y in(-.5,0,.5): d.text((P(y,0)[0]-10,P(y,0)[1]+12),'%.1f m'%y,fill=(0,0,0))
im.save(EV+'figures/own_recommended_USNM4734_front.png'); print(im.size)
