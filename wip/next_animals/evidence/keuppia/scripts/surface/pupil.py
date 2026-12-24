"""A daylight pupil between the two traced ones: area 18.1 % of the open pupil (light from above, soto2020)."""
import json, numpy as np
from PIL import Image, ImageDraw
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
O=json.load(open(K+'surface.json'))['outlines']
P=lambda n: np.array(O[n]['points'],float)
area=lambda p: .5*abs(np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]))
def level(p):
    # turn so that the two ends lie level
    l=p[p[:,0]<np.quantile(p[:,0],.2)].mean(0); r=p[p[:,0]>np.quantile(p[:,0],.8)].mean(0); a=-np.arctan2(r[1]-l[1],r[0]-l[0]); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); return p@R.T, np.degrees(a)
def edges(p,n=41):
    # dense outline, then highest and lowest point at each x
    q=np.vstack([p,p[:1]]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; t=np.linspace(0,s[-1],4000); d=np.c_[np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])]
    x0,x1=d[:,0].min(),d[:,0].max(); u=np.linspace(0,1,n); up=[];lo=[]
    for v in u:
        x=x0+v*(x1-x0); w=max(.004,.5/(n-1)*(x1-x0)); m=abs(d[:,0]-x)<w; up.append(d[m,1].max()); lo.append(d[m,1].min())
    return x0,x1,np.array(up),np.array(lo)
A,ra=level(P('pupil_bright_vulgaris')); B,rb=level(P('pupil_middle_vulgaris')); print('turned by',round(ra,1),round(rb,1),'areas',area(A).round(4),area(B).round(4))
EA,EB=edges(A),edges(B); W=10.5; dark=np.pi*4.5**2
def mix(f):
    a,b=[(1-f)*i+f*j for i,j in zip(EA,EB)][:2]; up=(1-f)*EA[2]+f*EB[2]; lo=(1-f)*EA[3]+f*EB[3]; x=np.linspace(a,b,len(up)); q=np.r_[np.c_[x,up],np.c_[x[::-1],lo[::-1]]]; return q*W
for f in (0,1): print('share',f,'area mm2',area(mix(f)).round(2),'of the open pupil',(area(mix(f))/dark).round(3))
fs=np.linspace(0,1,201); ar=np.array([area(mix(f)) for f in fs])/dark
out={}
for name,goal in (('front light 10.3 %',.103),('light from above 18.1 %',.181)):
    f=float(np.interp(goal,ar,fs)); q=mix(f); n=len(q)//2; h=q[:n,1]-q[::-1][:n,1]; x=q[:n,0]
    print(name,'mix',round(f,2),'width',np.ptp(q[:,0]).round(2),'height in the middle',h[n//2-2:n//2+3].mean().round(2),'largest height near the ends',h[:n//3].max().round(2),h[-n//3:].max().round(2),'area',area(q).round(2)); out[name]=q
q=out['light from above 18.1 %']; c=(q.max(0)+q.min(0))/2; q=q-c
json.dump({'recommended':q.round(2).tolist()},open(K+'work_surface/pupil.json','w'))
S=40; im=Image.new('RGB',(1500,420),'white'); D=ImageDraw.Draw(im)
E=[P('eye_opening_bright_vulgaris')*W,P('eye_opening_bright_vulgaris')*W,P('eye_opening_middle_vulgaris')*W]
for i,(p,t) in enumerate(((mix(0),'traced, bright lamp'),(q,'recommended: day, light from above'),(mix(1),'traced, middle light'))):
    f=lambda r: [(250+i*500+a*S,210-b*S) for a,b in r]
    D.polygon(f(E[i]),fill=(214,170,96),outline=(120,80,50)); D.polygon(f(p),fill=(12,12,14)); D.text((20+i*500,8),t,fill='black')
D.line([(20,400),(20+5*S,400)],fill='black',width=3); D.text((20,384),'5 mm',fill='black')
im.save(K+'work_surface/pupil.png')
