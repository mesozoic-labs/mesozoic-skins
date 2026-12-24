# recommended living feet of the RIGHT side: soles seen from above (x forward, y to the animal's left = inner side), hooves from above and from the side
import json,numpy as np
from scipy import ndimage as nd
from skimage import measure,draw
from PIL import Image,ImageDraw,ImageFont
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
O=json.load(open(D+'surface.json'))['outlines']; out={}
X,Y=np.meshgrid(np.arange(-60,460,1.),np.arange(-220,221,1.),indexing='ij'); KY=1.044
def ell(cx,cy,a,b,ang=0): c,s=np.cos(np.radians(ang)),np.sin(np.radians(ang)); u,v=(X-cx)*c+(Y-cy)*s,-(X-cx)*s+(Y-cy)*c; return (u/a)**2+(v/b)**2<=1
def cap(p,q,ra,rb):
    p,q=np.array(p,float),np.array(q,float); d=q-p; L=np.hypot(*d); d/=L; u=(X-p[0])*d[0]+(Y-p[1])*d[1]; v=-(X-p[0])*d[1]+(Y-p[1])*d[0]; r=ra+(rb-ra)*np.clip(u/L,0,1); return ((u>=0)&(u<=L)&(abs(v)<=r))|(np.hypot(X-q[0],Y-q[1])<=rb)|(np.hypot(X-p[0],Y-p[1])<=ra)
def edge(m,s=5,n=90):
    g=nd.gaussian_filter(m.astype(float),s); C=max(measure.find_contours(g,.5),key=len); C=C+[X.min(),Y.min()]; t=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; q=np.linspace(0,t[-1],n,endpoint=False); return np.c_[np.interp(q,t,C[:,0]),np.interp(q,t,C[:,1])]
# hoof from the bone: measured outlines of the toe bone of Sophie, made even, plus the horn
bt=np.array(O['hoof_bone_hindfoot_top']['points'],float); bs=np.array(O['hoof_bone_hindfoot_side']['points'],float)
def grow(P,s,g):   # smooth a closed outline, then push it out by g(x,y,nx,ny) mm
    t=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([P,P[:1]]),axis=0).T))]; q=np.linspace(0,t[-1],240,endpoint=False); Q=np.c_[np.interp(q,t,np.r_[P[:,0],P[0,0]]),np.interp(q,t,np.r_[P[:,1],P[0,1]])]; Q=nd.gaussian_filter1d(Q,s,axis=0,mode='wrap')
    a=np.roll(Q,-1,0)-np.roll(Q,1,0); n=np.c_[a[:,1],-a[:,0]]/np.hypot(*a.T)[:,None]; ar=.5*np.sum(Q[:,0]*np.roll(Q[:,1],-1)-np.roll(Q[:,0],-1)*Q[:,1]); n*=np.sign(ar)
    G=np.array([g(x,y,nx,ny) for (x,y),(nx,ny) in zip(Q,n)]); G=nd.gaussian_filter1d(G,4,mode='wrap'); return nd.gaussian_filter1d(Q+n*G[:,None],2,axis=0,mode='wrap')[::4]
top=grow(bt,5,lambda x,y,nx,ny: 8.3+2.6*max(nx,0) if x>12 else 8.3*max(0,x)/12); side=grow(bs,3,lambda x,y,nx,ny: (14.5 if ny<-.5 else 8.+2.5*max(nx,0)) if x>10 else (14.5 if ny<-.5 else 5.*max(0,x)/10))
top-= [top[:,0].min(),0]; side-=side.min(0)
print('hoof top l x w',np.ptp(top,axis=0),'side l x h',np.ptp(side,axis=0))
def fit(P,L,W): return P*[L/np.ptp(P[:,0]),W/np.ptp(P[:,1])]
def put(P,tip,ang):  # tip = where the front end stands
    c,s=np.cos(np.radians(ang)),np.sin(np.radians(ang)); q=P-[P[:,0].max(),(P[:,1].max()+P[:,1].min())/2]; return np.c_[q[:,0]*c-q[:,1]*s,q[:,0]*s+q[:,1]*c]+tip
# hind foot, right: heel pad and three blunt toes; digit II inner (+y), III middle, IV outer (-y)
hh=dict(III=((380,2),0,80,68),II=((358,101),9,84,68),IV=((322,-108),-16,72,62))
m=ell(160,0,160,128)|ell(190,-1,120,137)
for d,b,r in (('III',(225,0),58),('II',(215,76),58),('IV',(200,-80),56)):
    (tx,ty),a,L,W=hh[d]; ca,sa=np.cos(np.radians(a)),np.sin(np.radians(a)); m|=cap(b,(tx-W/2*.98*ca,ty-W/2*.98*sa),r,W/2+1)
S=edge(m,8); S-= [S[:,0].min(),0]; S[:,1]*=KY; print('hind sole',np.ptp(S,axis=0)); out['plan_sole_hindfoot_right']=S
for d,((tx,ty),a,L,W) in hh.items(): out['plan_hoof_hind_right_digit_%s'%d]=put(fit(top,L,W),(tx,ty*KY),a)
# fore foot, right: half moon, hollow behind; hooves on digits I and II (inner side) only
hf=dict(II=((166,24),4,72,72),I=((110,116),54,68,70))
m=((X/160.)**2+(Y/136.)**2<=1)&(X>=-2)|ell(20,96,34,38)|ell(20,-96,34,38); m&=~ell(-62,0,80,92)
for d,((tx,ty),a,L,W) in hf.items(): ca,sa=np.cos(np.radians(a)),np.sin(np.radians(a)); m|=cap((60,ty*.6),(tx-W/2*ca,ty-W/2*sa),40,W/2-1)
S=edge(m,7); x0=S[:,0].min(); S-=[x0,0]; print('fore sole',np.ptp(S,axis=0)); out['plan_sole_forefoot_right']=S
for d,((tx,ty),a,L,W) in hf.items(): out['plan_hoof_fore_right_digit_%s'%d]=put(fit(top,L,W),(tx-x0,ty),a)
out['plan_hoof_hind_III_side']=side*[80/np.ptp(side[:,0]),48/np.ptp(side[:,1])]
bs2=nd.gaussian_filter1d(bs,1.5,axis=0,mode='wrap')
json.dump({k:np.round(v,1).tolist() for k,v in out.items()},open(D+'work_surface/feet_plan.json','w'))
# picture
k=2.1; f=ImageFont.load_default(20); im=Image.new('RGB',(1500,1010),'white'); d=ImageDraw.Draw(im)
def P(q,ox,oy,s=k): return [tuple(p) for p in np.c_[ox-q[:,1]*s,oy-q[:,0]*s]]
def foot(n,hooves,ox,oy):
    d.polygon(P(out[n],ox,oy),fill=(214,196,172),outline='black')
    for h in hooves: d.polygon(P(out[h],ox,oy),fill=(120,104,90),outline='black'); c=out[h].mean(0); d.text((ox-c[1]*k-14,oy-c[0]*k-10),h.split('_')[-1],fill='white',font=f)
foot('plan_sole_hindfoot_right',[h for h in out if 'hoof_hind_right' in h],360,900); foot('plan_sole_forefoot_right',[h for h in out if 'hoof_fore' in h],1060,900)
d.text((20,10),'RIGHT feet from above: up = forward (x), left on the page = left of the animal (y) = inner side; mm',fill='black',font=f); d.text((200,40),'hind foot %d x %d mm'%tuple(np.ptp(out['plan_sole_hindfoot_right'],axis=0)),fill='black',font=f); d.text((800,470),'fore foot %d x %d mm (hooves on digits I and II only)'%tuple(np.ptp(out['plan_sole_forefoot_right'],axis=0)),fill='black',font=f)
for nm,(cx,cy) in {'heel pad, scales 5-7 mm on the inner side':(60,-20),'middle, scales 2-3 mm':(170,60)}.items(): d.text((360-60*k,900-cx*k-10),nm,fill=(90,30,20),font=ImageFont.load_default(16))
S=out['plan_hoof_hind_III_side']; s=4.; q=np.c_[950+S[:,0]*s,330-S[:,1]*s]; d.polygon([tuple(p) for p in q],fill=(150,134,118),outline='black'); q=np.c_[950+2*s+bs2[:,0]*s,330-(14+bs2[:,1])*s]; d.polygon([tuple(p) for p in q],fill=(240,232,214),outline=(90,30,20)); d.text((950,350),'hoof of digit III from the side, front to the right: 80 x 48 mm;',fill='black',font=ImageFont.load_default(16)); d.text((950,370),'pale = bone (measured), rest = horn; skin covers the rear 25 mm',fill='black',font=ImageFont.load_default(16))
d.line([(60,960),(60+100*k,960)],fill='black',width=5); d.text((60,970),'100 mm (feet)',fill='black',font=f); d.line([(950,110),(950+50*s,110)],fill='black',width=5); d.text((950,80),'50 mm (hoof)',fill='black',font=f)
im.save(D+'figures/plan_feet_and_hooves_NHMUK_R36730.png')
