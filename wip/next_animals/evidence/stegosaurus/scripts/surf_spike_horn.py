# living horn outline round the bone outlines of the four tail spikes (skeleton.json, outlines spike_*_side, read only)
# axes as there: x forward (front edge of the spike), y along the spike from the lowest bone point, mm
import json,numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFont
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
SK=json.load(open(D+'skeleton.json'))['outlines']; out={}
def step(t): t=np.clip(t,0,1); return t*t*(3-2*t)
for name in('L1','R1','L2','R2'):
    P=np.array(SK['spike_%s_side'%name]['points'],float); Q=np.vstack([P,P[:1]]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; t=np.arange(0,s[-1],.5); P=np.c_[np.interp(t,s,Q[:,0]),np.interp(t,s,Q[:,1])]
    u=P[:,1]-P[:,1].min(); v=P[:,0]; L=u.max(); front=name[1]=='1'; ss=np.arange(0,L,4.)
    fr=np.array([v[np.abs(u-a)<3.].max() for a in ss]); re=np.array([v[np.abs(u-a)<3.].min() for a in ss]); fr=nd.gaussian_filter1d(fr,2); re=nd.gaussian_filter1d(re,2)
    lost=30.; horn=90.; tot=L+lost+horn; skin=60. if front else 40.; tipr=5.; cut=L-45.
    S=np.r_[np.arange(0,tot-12,8.),np.linspace(tot-12,tot,13)]; f=np.interp(S,ss,fr); g=np.interp(S,ss,re); fc,gc=np.interp(cut,ss,fr),np.interp(cut,ss,re); mid=(fc+gc)/2
    # straight on: the middle line of the upper half is carried on to the tip
    w=(ss>.45*L)&(ss<.88*L); k=np.polyfit(ss[w],((fr+re)/2)[w],1); ml=np.polyval(k,S); ml=ml+(mid-np.polyval(k,cut))
    th=1+2*step((S-skin*.6)/(skin*.6))+2.*step((S-skin)/(.5*L)); kf=(5.*step((S-skin)/40.)*(1-step((S-.42*L)/(.16*L)))) if front else 0*S
    h0=(fc-gc)/2+5.; tt=np.clip((S-cut)/(tot-tipr-cut),0,1); half=h0*(1-tt)+tipr*tt+2.2*np.sin(np.pi*tt)*(1-tt); half=np.where(S>tot-tipr,np.sqrt(np.maximum(tipr**2-(S-(tot-tipr))**2,0)),half)
    F=np.where(S<cut,f+th+kf,ml+half); G=np.where(S<cut,g-th,ml-half); w=S<tot-14
    F=np.where(w,nd.gaussian_filter1d(F,1.2,mode='nearest'),F); G=np.where(w,nd.gaussian_filter1d(G,1.2,mode='nearest'),G)
    H=np.vstack([np.c_[F,S],np.c_[G,S][::-1]]); out[name]=dict(bone=P[::4].round(1).tolist(),horn=H.round(1).tolist(),L=float(L),skin=skin,total=float(tot),free=float(tot-skin))
    fw=lambda a:np.interp(skin+a*(tot-skin),S,F-G)
    print(name,'bone %.0f, horn tip %.0f, free %.0f; horn width front to back at 2/25/50/75/95 %% of the free length'%(L,tot,tot-skin),[round(float(fw(a))) for a in(.02,.25,.5,.75,.95)]); out[name]['widths']=[round(float(fw(a))) for a in(.02,.25,.5,.75,.95)]
json.dump(out,open(D+'work_surface/spike_horn.json','w'))
k=2.6; Wd,Hd=1500,1500; pic=Image.new('RGB',(Wd,Hd),'white'); d=ImageDraw.Draw(pic); f=ImageFont.load_default(20)
for name,ox in (('L1',240),('R1',620),('L2',980),('R2',1290)):
    q=out[name]; T=lambda P:[(ox+a*k,1390-b*k) for a,b in P]
    d.polygon(T(q['horn']),fill=(226,200,150),outline=(120,70,10)); d.polygon(T(q['bone']),fill=(160,172,184),outline=(60,80,110)); d.line([(ox-150,1390-q['skin']*k),(ox+150,1390-q['skin']*k)],fill=(205,30,30),width=3); d.text((ox-110,1402),'%s: %.0f -> %.0f mm'%(name,q['L'],q['total']),fill='black',font=f)
d.line([(40,1450),(40+100*k,1450)],fill='black',width=7); d.text((40,1462),'100 mm; front edge to the right; grey = bone, tan = horn (chosen), red = skin (chosen)',fill='black',font=f)
pic.save(D+'figures/plan_spike_horn_outlines_NHMUK_R36730.png')
