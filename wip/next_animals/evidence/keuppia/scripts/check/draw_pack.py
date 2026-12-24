"""Draws the recommendation from evidence.json ALONE: over the photograph of the holotype, from the side, from above, from the front, from behind."""
import json, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator as PC
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; E=json.load(open(P+'evidence.json')); Q=E['recommendation']; O=E['outlines']
body=np.array(Q['stations']['body']['rows'],float); HW,HH,FL=PC(body[:,0],body[:,2]),PC(body[:,0],body[:,3]),PC(body[:,0],body[:,5])
arm=np.array(Q['stations']['arm']['rows'],float); AW,AH=PC(arm[:,0],arm[:,2]),PC(arm[:,0],arm[:,3])
try: FT=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s); FT(10)
except Exception: FT=lambda s: ImageFont.load_default()
SS=2
RED,CY,YE,OR,BL,GR,MG,WH=(225,40,40),(0,190,205),(240,200,0),(245,130,20),(70,90,240),(30,170,70),(200,60,200),(255,255,255)
class Panel:
    def __init__(s,w,h,bg=(250,250,248)): s.im=Image.new('RGB',(w*SS,h*SS),bg); s.d=ImageDraw.Draw(s.im); s.w,s.h=w,h
    def line(s,pts,c,w=2,closed=False): p=[(float(a)*SS,float(b)*SS) for a,b in pts]; p=p+[p[0]] if closed else p; s.d.line(p,fill=c,width=int(w*SS),joint='curve')
    def poly(s,pts,fill,c=None,w=1): p=[(float(a)*SS,float(b)*SS) for a,b in pts]; s.d.polygon(p,fill=fill); (s.line(pts,c,w,True) if c else None)
    def dash(s,pts,c,w=2,n=7):
        pts=np.array(pts,float); L=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]; k=np.arange(0,L[-1],n)
        for a in k[::2]: q=np.linspace(a,min(a+n,L[-1]),5); s.line(np.c_[np.interp(q,L,pts[:,0]),np.interp(q,L,pts[:,1])],c,w)
    def circ(s,x,y,r,c,w=2,fill=None): s.d.ellipse(((x-r)*SS,(y-r)*SS,(x+r)*SS,(y+r)*SS),outline=c,width=int(w*SS),fill=fill)
    def text(s,x,y,t,c=(20,20,20),z=13): s.d.text((x*SS,y*SS),t,fill=c,font=FT(z*SS))
    def out(s): return s.im.resize((s.w,s.h),Image.LANCZOS)
def ribbon(pts,wid):
    pts=np.array(pts,float); t=np.gradient(pts,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]; return np.r_[pts+n*wid[:,None]/2,(pts-n*wid[:,None]/2)[::-1]]
def dense(p,n=120):
    p=np.array(p,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; q=np.linspace(0,s[-1],n); return q,np.array([PC(s,p[:,k])(q) for k in range(p.shape[1])]).T
# ---------- panel 1: over the photograph (600 dpi crop; frame in evidence.json about.holotype_scale)
mm=0.1388; T=Image.open(P+'work_fossils/t138/holo_overview_600.png').convert('RGB'); f=0.60; W,H=int(T.width*f),int(T.height*f)
p1=Panel(W,H); p1.im.paste(T.resize((W*SS,H*SS),Image.LANCZOS)); px=lambda x,y:((597-np.asarray(y)/mm)*f,(1387-np.asarray(x)/mm)*f)
xs=np.r_[np.linspace(-128,-122,40),np.linspace(-121.5,0,160)]
def outl(h,both=True): a=np.c_[px(xs,h(xs))]; b=np.c_[px(xs,-h(xs))]; return np.r_[a,b[::-1]]
fos=[[],[]]; w=[m for m in E['measurements'] if m['id']=='ho_width_profile'][0]['value']; mid=PC([r[0] for r in w],[(r[2]+r[3])/2 for r in w]); m_=lambda x: mid(np.clip(x,-127,-8))
p1.dash(np.r_[np.c_[px(xs,FL(xs)+m_(xs))],np.c_[px(xs,-FL(xs)+m_(xs))][::-1]],RED,2,6); p1.line(np.r_[np.c_[px(xs,HW(xs)+m_(xs))],np.c_[px(xs,-HW(xs)+m_(xs))][::-1]],RED,2.2)
AN=[k for k in O if k.startswith('holotype_arm') and 'sucker' not in k]
for k in AN:
    pts=np.array(O[k]['points'],float); q,c=dense(pts); s0=float(np.hypot(*pts[0])); s=q+s0; c=c[s<188]; s=s[s<188]
    r=ribbon(c,AW(s)); p1.line(np.c_[px(r[:,0],r[:,1])],CY,1.4,True); p1.text(*[float(v) for v in px(*c[-1])],k.replace('holotype_arm_','').replace('_centreline',''),CY,11)
for sgn in (1,-1): x,y=px(Q['joints']['others']['rows'][0][2],sgn*Q['joints']['others']['rows'][0][3]); p1.circ(float(x),float(y),7.5/mm*f,YE,2)
for k in O:
    if k.startswith('holotype_eye') and not k.endswith('_surface'): v=np.array(O[k]['points']); p1.dash(np.c_[px(v[:,0],v[:,1])],YE,1.4,4)
    if k in('holotype_blade_left','holotype_blade_right'): v=np.array(O[k]['points']); p1.line(np.c_[px(v[:,0],v[:,1])],OR,1.8,True)
    if k in('holotype_crust_left_free_edge','holotype_crust_right_free_edge','holotype_crust_left','holotype_crust_right'): v=np.array(O[k]['points']); p1.line(np.c_[px(v[:,0],v[:,1])],BL,1.4)
fo=np.array(O['recommended_fin_left_top_view']['points'])
for sgn in (1,-1): p1.dash(np.c_[px(fo[:,0],sgn*fo[:,1]+float(m_(-112)))],GR,1.8,5)
x0,y0=px(-133,-22); L50=50/mm*f; p1.poly([(x0-4,y0-24),(x0+L50+4,y0-24),(x0+L50+4,y0+6),(x0-4,y0+6)],(20,20,20)); p1.line([(x0,y0),(x0+L50,y0)],WH,4); p1.text(float(x0)+L50/2-26,float(y0)-22,'50 mm',WH,14)
im1=p1.out()
# ---------- drawn views, scale 3.2 px per mm
Z=3.0
def view(w,h,ox,oy,fx,fy,title):
    p=Panel(w,h); p.text(10,6,title,z=15); p.line([(w-20-50*Z,h-16),(w-20,h-16)],(20,20,20),3); p.text(w-20-50*Z,h-36,'50 mm',z=12); return p,(lambda q: np.c_[ox+Z*fx(np.asarray(q,float)),oy+Z*fy(np.asarray(q,float))])
NP=Q['neutral_pose']['arms']; web={r[0]:r for r in Q['stations']['web']['rows']}; fin=Q['stations']['fin_left']['rows']; fu=np.array(Q['stations']['funnel']['rows'],float)
def cut(a,s0): q,c=dense(NP[a],400); return np.array([np.interp(s0,q*188/q[-1],c[:,k]) for k in range(3)])
PAIR={'A':('I_left','I_right'),'B':('I_left','II_left'),'C':('II_left','III_left'),'D':('III_left','IV_left'),'E':('IV_left','IV_right')}
def webline(k,mirror=False):
    a,b=PAIR[k]; d,e=web[k][2],web[k][3]; A,B=cut(a,e),cut(b,e); M=(cut(a,d)+cut(b,d))/2; t=np.linspace(0,1,21)[:,None]; C=2*M-(A+B)/2; q=(1-t)**2*A+2*t*(1-t)*C+t**2*B
    if mirror: q=q*[1,-1,1]
    return q
eye=Q['joints']['others']['rows'][0][2:5]; op=np.array(Q['mantle']['opening']['edge_left_half']); sh=np.array([r[1:] for r in Q['shell_inside']['place_in_the_living_body']['rows']],float)
def arms(p,X,vis=lambda a:True,ax=(0,2)):
    for a in ('IV_left','IV_right','III_left','III_right','II_left','II_right','I_left','I_right'):
        if not vis(a): continue
        q,c=dense(NP[a]); r=ribbon(X(c),AW(np.minimum(q,188))*Z); p.poly(r,(205,238,240),CY,1.2)
        for j in NP[a][:-1]: p.circ(*X([j])[0],1.8,(0,110,120),1)
WB,HB=1010,470
# side view (from the animal's left)
p2,X2=view(WB,HB,410,225,lambda q:q[:,0],lambda q:-q[:,2],'side view from the animal\'s right, neutral pose (back up, arms to the right)')
arms(p2,X2,lambda a:a.endswith('right'))
p2.poly(X2(np.r_[np.c_[xs,0*xs,HH(xs)],np.c_[xs,0*xs,-HH(xs)][::-1]]),(255,232,228),RED,2.2)
t_=np.array([[fu[i,0],0,fu[i,2]] for i in range(5)]); r=ribbon(X2(t_),fu[:,4]*Z); p2.line(r,MG,1.8,True); p2.line(X2(op),MG,2.4); p2.circ(*X2([eye])[0],7.5*Z,YE,2.4)
e=Q['eyes']['pupil_recommended']['value']; c=X2([eye])[0]; p2.line([(c[0]-e['width']/2*Z,c[1]),(c[0]+e['width']/2*Z,c[1])],(20,20,20),e['middle_height']*Z)
for k in 'BCD': p2.line(X2(webline(k)),GR,1.6)
rt=np.array([[-102.5,20.2,8.9],[-122,13.2,5.6]]); tipf=np.array([fin[-1][1],fin[-1][3],fin[-1][4]]); p2.line(X2(np.array([rt[0],tipf,rt[1],rt[0]])),GR,2)
p2.line(X2(sh[[0,1,5]]),OR,3); p2.line(X2(sh[[2,3,4]]),BL,3)
for r in Q['joints']['body']['rows']: p2.circ(*X2([[r[2],0,0]])[0],3,(120,0,0),1.4,(255,255,255))
# top view
p3,X3=view(WB,HB,410,235,lambda q:q[:,0],lambda q:-q[:,1],'top view, the animal\'s left up (y up)')
arms(p3,X3); p3.poly(X3(np.r_[np.c_[xs,HW(xs),0*xs],np.c_[xs,-HW(xs),0*xs][::-1]]),(255,232,228),RED,2.2); p3.dash(X3(np.r_[np.c_[xs,FL(xs),0*xs],np.c_[xs,-FL(xs),0*xs][::-1]]),RED,1.3,5)
for sgn in (1,-1):
    p3.circ(*X3([[eye[0],sgn*eye[1],0]])[0],7.5*Z,YE,2.2); p3.line(X3(np.c_[fo[:,0],sgn*fo[:,1],0*fo[:,0]]),GR,2.2); q=sh*[1,sgn,1]; p3.line(X3(q[[0,1,5]]),OR,3); p3.line(X3(q[[2,3,4]]),BL,3)
p3.line(X3(webline('A')),GR,1.6); [p3.line(X3(webline('B',m)),GR,1.6) for m in (False,True)]
# front view (looking at the arms, from +x)
WF,HF=505,520
p4,X4=view(WF,HF,WF/2,250,lambda q:q[:,1],lambda q:-q[:,2],'front view (the animal\'s left is on the right)')
t=np.linspace(0,2*np.pi,120); el=lambda x,h=HW,v=HH:np.c_[0*t+x,h(x)*np.cos(t),v(x)*np.sin(t)]
for sgn in (1,-1): p4.line(X4(np.array([rt[0],tipf,rt[1]])*[1,sgn,1]),GR,2)
p4.poly(X4(el(-88)),(255,240,238),RED,2)
for sgn in (1,-1): p4.circ(*X4([[eye[0],sgn*eye[1],eye[2]]])[0],7.5*Z,YE,2.2)
p4.line(X4(el(-15.6)),RED,1.4); p4.line(X4(el(0)),RED,1.4)
arms(p4,X4); [p4.line(X4(webline(k,m)),GR,1.6) for k in 'ABCDE' for m in (False,True)]; p4.circ(*X4([[0,0,fu[-1,2]]])[0],4.5*Z,MG,2)
p5,X5=view(WF,HF,WF/2,250,lambda q:q[:,1]*-1,lambda q:-q[:,2],'from behind (the animal\'s left is on the left)')
for sgn in (1,-1): p5.line(X5(np.array([rt[0],tipf,rt[1],rt[0]])*[1,sgn,1]),GR,2)
for x in (-88,-106,-118,-125): p5.line(X5(el(x)),RED,2 if x==-88 else 1.2)
for sgn in (1,-1): q=sh*[1,sgn,1]; p5.line(X5(q[[0,1,5]]),OR,3); p5.line(X5(q[[2,3,4]]),BL,3)
p5.dash(X5(np.c_[0*t-88,FL(-88)*np.cos(t),0*t]),RED,1.2,5); p5.text(150,430,'dashed line: width on the slab, 62.6 mm',z=11)
R=np.vstack([np.array(p2.out()),np.array(p3.out()),np.hstack([np.array(p4.out()),np.array(p5.out())])]); hh_=max(R.shape[0],im1.height)
Cc=np.full((hh_+84,im1.width+10+R.shape[1],3),255,np.uint8); Cc[84:84+im1.height,:im1.width]=np.array(im1); Cc[84:84+R.shape[0],im1.width+10:]=R; I=Image.fromarray(Cc); d=ImageDraw.Draw(I)
d.text((10,6),'Keuppia levante: the recommendation of evidence.json over the holotype MSNM i26320a (left) and as a living animal in the neutral pose (right)',fill=(0,0,0),font=FT(18))
d.text((10,32),'red = body (solid: living, dashed: flattened on the slab), cyan = arm width table (left: laid along the fossil arms), yellow = eyeball (dashed: capsule on the fossil), orange = shell blades, blue = crusts,',fill=(0,0,0),font=FT(13))
d.text((10,52),'green = fins (an inference) and web (chosen), pink = funnel and mantle opening, dots = joints. Everything is drawn from the tables of evidence.json only (scripts/check/draw_pack.py).',fill=(0,0,0),font=FT(13))
I.save(P+'figures/recommended_three_views_over_the_fossil.png'); print(I.size)

# ---------- sucker side of one arm, from recommendation.suckers.positions
pos=np.array(Q['suckers']['positions']['rows'],float); Wd=1720; k=Wd/190.
p=Panel(Wd,700); p.text(10,6,'sucker side of one 188 mm arm, from recommendation.suckers.positions: %d suckers per row'%int(pos[:,1].max()),z=16)
def strip(s0,s1,y,z,x0=8):
    s=np.linspace(max(s0,0),min(s1,188),300); up=np.c_[x0+(s-s0)*z,y-AW(s)/2*z]; lo=np.c_[x0+(s-s0)*z,y+AW(s)/2*z]; p.poly(np.r_[up,lo[::-1]],(222,204,186),(120,90,70),1.2)
    for r in pos:
        if not s0-3<r[2]<s1+3: continue
        X_,Y_=x0+(r[2]-s0)*z,y-r[5]*z; R_=r[3]/2*z
        if X_-R_<2 or X_+R_>Wd-2: continue
        p.circ(X_,Y_,R_,(150,105,85),1,(196,156,136)); p.circ(X_,Y_,R_*0.84,(170,130,110),0.7,(228,222,212)); p.circ(X_,Y_,R_*0.21,(90,75,70),0.7,(110,95,88))
strip(0,190,75,k); z=24.
for i,(a_,b_) in enumerate(((0,71),(71,142),(142,190))):
    y=[235,430,590][i]; strip(a_,b_,y,z); p.text(10,y-[128,92,62][i],'%d to %d mm from the mouth'%(a_,min(b_,188)),z=13)
p.line([(Wd-30-10*z,680),(Wd-30,680)],(0,0,0),3); p.text(Wd-30-10*z,655,'10 mm (enlarged pieces)',z=12); im=p.out(); im.save(P+'figures/recommended_sucker_layout_checked.png'); print(im.size)
