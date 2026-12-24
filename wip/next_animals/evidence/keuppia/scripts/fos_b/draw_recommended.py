"""Picture of the recommended body from above and from the left side, with the flattened fossil (grey) and the main project's model (blue)."""
import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/fos_b')
from part_recommend import R
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
g=json.load(open(K+'work_fossils/geo.json')); G,O=g['G'],g['O']; h=json.load(open(K+'work_fossils/geo2.json')); H,Q=h['H'],h['Q']; M=np.array(json.load(open(K+'work_fossils/model/profile.json')))
s=6; X0,X1=-135,198; HY=74; W=int((X1-X0)*s); Hh=int(2*HY*s); pad=70
im=Image.new('RGB',(W,2*Hh+2*pad+60),'white'); d=ImageDraw.Draw(im,'RGBA')
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24); f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
except Exception: F=f2=ImageFont.load_default()
def tr(p,row): p=np.array(p,float); return [(float((a-X0)*s),float(pad+row*(Hh+pad)+(HY-b)*s)) for a,b in p]   # y (left) or z (back) points up in the picture
def grid(row):
    for x in range(-130,199,10): d.line(tr([[x,-HY],[x,HY]],row),fill=(0,0,0,40 if x%50 else 110),width=1); 
    for y in range(-70,71,10): d.line(tr([[X0,y],[X1,y]],row),fill=(0,0,0,40 if y%50 else 110),width=1)
    for x in range(-120,199,20): d.text((tr([[x,0]],row)[0][0]-14,pad+row*(Hh+pad)+Hh-22),str(x),fill=(0,0,0),font=f2)
    for y in range(-60,61,20): d.text((4,tr([[0,y]],row)[0][1]-10),str(y),fill=(0,0,0),font=f2)
def band(c,w):
    c=np.array(c,float); t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]; w=np.array(w)[:,None]/2; return np.r_[c+n*w,(c-n*w)[::-1]]
aw=np.array(G['arm_width']); st=np.array(G['stations']); t=np.linspace(0,1,41)
for row,(i,j) in enumerate(((0,1),(0,2))):
    grid(row)
    arms=[(k,np.array(v)) for k,v in H['pose'].items()]; other=2 if j==1 else 1
    arms.sort(key=lambda a:(a[1][:,other].mean() if j==1 else a[1][:,other].mean()))
    for k,v in arms:
        u=np.linspace(0,1,11); c=np.c_[np.interp(t,u,v[:,0]),np.interp(t,u,v[:,j])]; w=np.interp(t,aw[:,0],aw[:,2 if j==1 else 3]); far=v[:,other].mean()<0
        d.polygon(tr(band(c,w),row),fill=(235,170,150,70 if far else 150),outline=(170,60,40,255))
    hb=st[:,2 if j==1 else 3]; body=np.r_[np.c_[st[:,0],hb],np.c_[st[:,0],-hb][::-1]]; d.polygon(tr(body,row),fill=(225,120,100,110)); d.line(tr(np.r_[body,body[:1]],row),fill=(190,30,20,255),width=4)
    if j==1:
        fl=np.array(G['flat']); fo=np.r_[np.array(O['body_left_edge']),np.array(O['body_right_edge'])[::-1]]; d.line(tr(fo,row),fill=(90,90,90,255),width=3)
        for sg in (1,-1):
            f=np.array(Q['recommended_fin_left_top_view'])*[1,sg]; d.polygon(tr(f,row),fill=(240,190,60,140)); d.line(tr(f,row),fill=(180,110,0,255),width=3)
        for n in ('blade_left','blade_right'): b=np.array(O[n]); d.line(tr(np.r_[b,b[:1]],row),fill=(200,90,0,255),width=3)
        for n in ('crust_left','crust_right'): b=np.array(O[n]); d.polygon(tr(b,row),fill=(60,90,220,110))
        for n in ('ink_sac','buccal_mass'): b=np.array(O[n]); d.line(tr(np.r_[b,b[:1]],row),fill=(30,30,30,255),width=2)
        mo=np.r_[np.c_[M[:,0],M[:,2]],np.c_[M[:,0],M[:,1]][::-1]]
    else:
        f=H['fin_recommended']; d.line(tr([[f['root_front'][0],f['root_front'][2]],[f['root_rear'][0],f['root_rear'][2]]],row),fill=(180,110,0,255),width=8)
        fu=np.array(R['funnel']['centreline']['value'])[:,[0,2]]; d.polygon(tr(band(fu,R['funnel']['width_at_these_points']['value']),row),outline=(120,30,120,255),fill=(200,120,200,60))
        mo=np.r_[np.c_[M[:,0],M[:,4]-10],np.c_[M[:,0],M[:,3]-10][::-1]]
    d.line(tr(np.r_[mo,mo[:1]],row),fill=(20,80,220,255),width=3)
    for c in R['eyes']['centre']['value']:
        q=np.linspace(0,2*np.pi,40); d.polygon(tr(np.c_[c[0]+7.5*np.cos(q),c[j]+7.5*np.sin(q)],row),outline=(0,0,0,255),fill=(255,255,255,120))
        if j==2: break
    d.text((330,pad+row*(Hh+pad)-34),('FROM ABOVE (y to the animal\'s left is up)' if j==1 else 'FROM THE LEFT SIDE (z, the back, is up)')+'   mm, 10 mm grid',fill=(0,0,0),font=F)
d.text((10,2*Hh+2*pad+16),'red: recommended living body and arms   grey: holotype as flattened   blue line: main project model   yellow: fins (chosen, removable)   orange/blue: shell blades and crusts (flattened)   violet: funnel',fill=(0,0,0),font=f2)
im.save(K+'figures/recommended_body_top_and_side.png'); print(im.size)
