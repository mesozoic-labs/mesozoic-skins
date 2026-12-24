"""Recommended armour on the recommended body: base points, skin points, tips, outlines in world axes, composite pictures."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import json,numpy as np
from sk_flesh import ST,HIND,FORE,interp,section
from PIL import Image,ImageDraw,ImageFont
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; OUT=E+'work_skel/'
PT={int(k):v for k,v in json.load(open(OUT+'plate_true.json')).items()}; AR={int(k):v for k,v in json.load(open(OUT+'armour.json')).items()}; SPK=json.load(open(OUT+'spikes.json'))
A=np.array(ST); top=lambda x:np.interp(x,A[:,0],A[:,1])
def slope(x,h=.06): return (top(x+h)-top(x-h))/(2*h)
# number: x of the base centre, tilt outward (deg), side offset (m), share of the height below the skin
from sk_place import PLACE
TL={1:(5,.010,.33),2:(5,.010,.33),3:(5,.012,.33),4:(6,.012,.32),5:(8,.015,.30),6:(15,.018,.28),7:(14,.025,.20),8:(13,.028,.19),9:(14,.030,.18),10:(13,.032,.18),11:(15,.034,.18),12:(14,.035,.18),13:(11,.035,.18),14:(13,.033,.18),15:(13,.030,.18),16:(11,.026,.18),17:(12,.022,.19),18:(8,.018,.21),19:(6,.014,.25)}
POS={n:(PLACE[n]['skin'][0],)+TL[n] for n in TL}; P14=np.array(json.load(open(OUT+'type_plate14.json'))['sophie_mm'])
rec={}
for n,(x,tl,off,emb) in POS.items():
    side=1 if n%2==0 else -1
    if n==14: P=P14
    else: P=np.array(PT[n]['P'])
    P=P/1000.; H=np.ptp(P[:,1]); s=np.degrees(np.arctan(slope(x))); pitch=(s+PLACE[n]['pitch_column'])/2 if n<13 else np.clip(s,-38,38)
    p=np.radians(pitch); t=np.radians(tl)*side; f=np.array([np.cos(p),0,np.sin(p)]); up0=np.array([-np.sin(p),0,np.cos(p)]); up=up0*np.cos(t)+np.array([0,1.,0])*np.sin(t); 
    skin=np.array([x,side*off,top(x)-.002-(.0 if n>6 else 0)]); e=emb*H; base=skin-up*e
    W=base+P[:,:1]*f+P[:,1:]*up; tip=W[np.argmax((W-base)@up)]
    # crossing of the outline with the skin line (height e above the base)
    q=np.r_[P,P[:1]]; xs=[a[0]+(b[0]-a[0])*(e-a[1])/(b[1]-a[1]) for a,b in zip(q[:-1],q[1:]) if (a[1]-e)*(b[1]-e)<0]; low=P[P[:,1]<.06*H]
    rec[n]=dict(side='left' if side>0 else 'right',x=x,tilt=tl,pitch=float(pitch),embedded=float(e),H=float(H),L=float(np.ptp(P[:,0])),base_bottom=base,base_rear=base+f*low[:,0].min(),base_front=base+f*low[:,0].max(),skin_mid=skin,skin_rear=skin+f*min(xs),skin_front=skin+f*max(xs),tip=tip,top=W[np.argmax(W[:,2])],world=W,f=f,up=up,base_len=float(np.ptp(low[:,0])),skin_len=float(max(xs)-min(xs)))
# spikes: mirrored mean of the mount, base set on the flank of the recommended tail
sp={}
for i,(a,b) in enumerate((('L1','R1'),('L2','R2')),1):
    m=np.array([1,-1,1.]); L=np.array(SPK[a]['dir']); R=np.array(SPK[b]['dir'])*m; d=L+R; d/=np.linalg.norm(d); b0=(np.array(SPK[a]['base'])+np.array(SPK[b]['base'])*m)/2; ln=(.3775,.348)[i-1]
    x=(-2.41,b0[0])[i-1]; hw,zw=np.interp(x,A[:,0],A[:,3]),np.interp(x,A[:,0],A[:,4]); zb=zw+.55*(top(x)-zw); yb=.62*hw
    sp[i]=dict(base=np.array([x,yb,zb]),dir=d,length=ln,tip=np.array([x,yb,zb])+d*ln)
if __name__=='__main__':
    for n,r in rec.items(): print('%2d %-5s x %.3f pitch %+.0f H %.3f emb %.3f base %s skin %.3f..%.3f z %.3f tip %s'%(n,r['side'],r['x'],r['pitch'],r['H'],r['embedded'],np.round(r['base_bottom'],3),r['skin_rear'][0],r['skin_front'][0],r['skin_mid'][2],np.round(r['tip'],3)))
    for i,s in sp.items(): print(i,{k:np.round(v,3) for k,v in s.items()},'rise %.0f back %.0f out %.0f'%(np.degrees(np.arcsin(s['dir'][2])),np.degrees(np.arctan2(-s['dir'][0],np.hypot(s['dir'][1],s['dir'][2]))),np.degrees(np.arctan2(s['dir'][1],s['dir'][2]))))
    Z=np.load(OUT+'posed.npz'); V,F,part,fr=Z['V'],Z['F'],Z['part'],Z['fr']; from sk_common import PL,SP
    keep=~np.isin(fr,list(PL.values())+list(SP.values())); T=V[F[keep]]; ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); g=np.random.default_rng(2); k=g.choice(len(T),160000,p=ar/ar.sum()); u=g.random((160000,2)); s=np.sqrt(u[:,:1]); Q=(1-s)*T[k,0]+s*(1-u[:,1:])*T[k,1]+s*u[:,1:]*T[k,2]
    s2=420; W2=int(5.85*s2); hs=int(2.75*s2); ht=int(1.45*s2); I=Image.new('RGB',(W2+int(1.5*s2),hs+ht),'white'); d=ImageDraw.Draw(I); fx=lambda x:(x+2.95)*s2; fz=lambda z:(2.68-z)*s2; fy=lambda y:hs+(.72-y)*s2; fr2=lambda y:W2+(.75+y)*s2; fs=ImageFont.load_default(14)
    poly=[(fx(a[0]),fz(a[1])) for a in A]+[(fx(a[0]),fz(a[2])) for a in A[::-1]]
    HEAD=[(2.42,1.338,1.092,.098),(2.50,1.290,1.085,.092),(2.56,1.272,1.086,.087),(2.62,1.243,1.086,.074),(2.68,1.207,1.077,.056),(2.74,1.176,1.061,.046),(2.79,1.128,1.056,.034),(2.815,1.092,1.074,.012)]
    hp=[(fx(a[0]),fz(a[1])) for a in HEAD]+[(fx(a[0]),fz(a[2])) for a in HEAD[::-1]]
    for n in sorted(rec,key=lambda n:rec[n]['side']): d.polygon([(fx(a[0]),fz(a[2])) for a in rec[n]['world']],fill=(200,150,120) if rec[n]['side']=='right' else (225,185,160),outline=(90,50,30))
    for L in (HIND,FORE):
        for a,b in zip(L[:-1],L[1:]): d.polygon([(fx(a[0]-a[3]),fz(a[2])),(fx(a[0]+a[3]),fz(a[2])),(fx(b[0]+b[3]),fz(b[2])),(fx(b[0]-b[3]),fz(b[2]))],fill=(205,215,190))
    d.polygon(poly,fill=(205,215,190),outline=(60,80,40)); d.polygon(hp,fill=(205,215,190),outline=(60,80,40))
    for p in Q: d.point((fx(p[0]),fz(p[2])),fill=(150,140,110)); d.point((fx(p[0]),fy(p[1])),fill=(190,180,150))
    for n,r in rec.items(): d.line([(fx(a[0]),fz(a[2])) for a in r['world']],fill=(90,50,30)); d.line([(fx(a[0]),fy(a[1])) for a in r['world']],fill=(150,80,50)); d.text((fx(r['tip'][0])-6,fz(r['tip'][2])-16),str(n),fill=(0,0,0),font=fs)
    for i,s in sp.items():
        for m in (1,-1): d.line([(fx(s['base'][0]),fz(s['base'][2])),(fx(s['tip'][0]),fz(s['tip'][2]))],fill=(90,50,30),width=5); d.line([(fx(s['base'][0]),fy(m*s['base'][1])),(fx(s['tip'][0]),fy(m*s['tip'][1]))],fill=(90,50,30),width=5)
    d.line([(fx(a[0]),fy(a[3])) for a in A],fill=(60,80,40),width=2); d.line([(fx(a[0]),fy(-a[3])) for a in A],fill=(60,80,40),width=2); d.line([(fx(a[0]),fy(a[3])) for a in HEAD],fill=(60,80,40),width=2); d.line([(fx(a[0]),fy(-a[3])) for a in HEAD],fill=(60,80,40),width=2)
    # front view
    for a in ST: S=section(a); d.line([(fr2(w),fz(z)) for w,z in S],fill=(150,170,130)); d.line([(fr2(-w),fz(z)) for w,z in S],fill=(150,170,130))
    for n,r in rec.items(): d.line([(fr2(a[1]),fz(a[2])) for a in r['world']],fill=(150,80,50))
    for L in (HIND,FORE):
        for m in (1,-1): d.line([(fr2(m*(a[1]+a[4])),fz(a[2])) for a in L],fill=(60,80,40)); d.line([(fr2(m*(a[1]-a[4])),fz(a[2])) for a in L],fill=(60,80,40))
    for x in np.arange(-2.75,2.8,.25): d.line([(fx(x),hs-6),(fx(x),hs)],fill=(0,0,160)); d.text((fx(x)+2,hs-20),'%.2f'%x,fill=(0,0,160),font=fs)
    for z in np.arange(0,2.6,.25): d.line([(0,fz(z)),(10,fz(z))],fill=(0,0,160)); d.text((12,fz(z)-8),'%.2f'%z,fill=(0,0,160),font=fs)
    I.save(OUT+'rec_views.png'); print(I.size)
