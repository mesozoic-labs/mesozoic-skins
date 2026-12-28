# rough own sketch to test the colours and the bars of surface.json on a side view. The outline is only a stand-in, it is no evidence.
import json,numpy as np
from PIL import Image,ImageDraw,ImageFilter
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
R=json.load(open(B+'surface.json'))['recommendation']; C={c['name']:np.array(c['srgb']) for c in R['colours']['table']}; P=R['colour_pattern']
K=300; X0,X1,Z1=-4.25,3.15,2.55; W,H=int((X1-X0)*K),int((Z1+0.12)*K)
img=np.ones((H,W,3))*np.array(C['dust'])*0+np.array([0.80,0.83,0.85]); img[int((Z1)*K)-8:]=np.array([0.745,0.66,0.515])
px=lambda x,z:(np.clip(((np.asarray(x)-X0)*K).astype(int),0,W-1),np.clip(((Z1-np.asarray(z))*K).astype(int),0,H-1))
st=[('a',1.0,(-4.1,1.72),(-4.1,1.69)),('a',.75,(-3.07,1.79),(-3.07,1.66)),('a',.5,(-2.05,1.87),(-2.05,1.60)),('a',.25,(-1.02,1.95),(-1.02,1.50)),('a',.12,(-.49,2.01),(-.49,1.36)),('t',1.0,(0,2.05),(0,1.18)),('t',.75,(.325,2.06),(.325,1.12)),('t',.5,(.65,2.05),(.65,1.07)),('t',.25,(.975,2.02),(.975,1.08)),('t',0.,(1.30,1.97),(1.30,1.17)),('n',1.,(1.46,1.96),(1.62,1.40)),('n',.75,(1.62,1.97),(1.84,1.57)),('n',.5,(1.80,2.05),(1.99,1.71)),('n',.25,(1.98,2.16),(2.12,1.81)),('n',0.,(2.17,2.23),(2.24,1.87))]
L=[]  # one running coordinate g in metres along the body
def g_of(part,v): return {'a':-4.1*v,'t':1.30*(1-v),'n':1.46+0.95*(1-v)}[part]
gs=np.array([g_of(p,v) if not(p=='t' and v==1.0) else 0. for p,v,_,_ in st]); up=np.array([s[2] for s in st]); lo=np.array([s[3] for s in st])
g=np.linspace(gs[0],gs[-1],5200); h=np.linspace(0,1,700); G,Hh=np.meshgrid(g,h)
U=np.stack([np.interp(g,gs,up[:,i]) for i in (0,1)],-1); Lw=np.stack([np.interp(g,gs,lo[:,i]) for i in (0,1)],-1)
XY=Lw[None]*(1-Hh[...,None])+U[None]*Hh[...,None]
rng=np.random.default_rng(3); noise=np.asarray(Image.fromarray((rng.random((60,420))*255).astype('uint8')).resize((5200,700),Image.BICUBIC),float)/255-.5
fine=rng.random((700,5200))
hh=[a for a,_ in P['heights']]; cc=np.array([C[n] for _,n in P['heights']]); hv=Hh+0.08*noise+np.where(G>1.4,0.05,0); col=np.stack([np.interp(hv,hh,cc[:,i]) for i in range(3)],-1)
tail=G<-0.35; pale=np.stack([np.interp(hv,[0,.25,.45,.9],[C['belly'][i],C['tail_pale'][i],C['tail_pale'][i],C['back'][i]]) for i in range(3)],-1); w=np.clip((-0.2-G)/0.5,0,1)[...,None]; col=col*(1-w)+pale*w
def bar(col,g0,lean,ends,width,fork,gap,dep=0.75):
    d=Hh; off=np.tan(np.radians(lean))*(1-d)*dep; dist=(G-(g0-off))*1000+22*noise*2
    wd=np.interp(d,[ends,0.6 if ends<0.55 else (ends+.9)/2,0.9],[width[2],width[1],width[0]])
    half=wd/2
    if fork:
        k=np.clip((fork-d)/0.25,0,1)*wd*0.75; dist=np.minimum(np.abs(dist-k),np.abs(dist+k)); half=np.where(d<fork,half*0.62,half)
    else: dist=np.abs(dist)
    p=np.clip((half-dist)/18+0.5,0,1)*np.clip((d-ends)/0.10,0,1)
    if gap: p*=1-np.clip(1-np.abs(d-(gap[0]+gap[1])/2)/((gap[1]-gap[0])/2+0.02),0,1)*1.5>0.5
    on=(fine<p)[...,None]; dark=np.where((d<ends+0.15)[...,None],C['bar_low'],C['bar']); return np.where(on,dark,col)
for b in P['bars']['left']:
    k,v=b['place'].split(); e=b['ends_h'] if isinstance(b['ends_h'],float) else 0.15
    col=bar(col,g_of(k,float(v)) if not(k=='t' and float(v)>1) else -1.3*(float(v)-1),b['lean'],e,b['width'],b['fork'],b['gap'])
T=P['tail_rings']
for a,wd in zip(T['places_a'],T['width_mm']): col=bar(col,-4.1*a,3,0.25 if a<=0.30 else -0.12,[wd,wd*.9,wd*.7],0,None,0.4)
col=np.where((G<-4.1*0.94)[...,None],C['tail_tip'],col)
shade=(0.72+0.36*np.clip(np.sin(np.pi*np.clip(Hh*0.80+0.12,0,1)),0,1)+0.05*(Hh-.5))[...,None]; col=np.clip(col*shade*(1+0.05*(fine[...,None]-.5)*2),0,1)
def poly(pts,c0,c1=None,z0=0,z1=1,sh=1.):
    m=Image.new('L',(W,H)); ImageDraw.Draw(m).polygon([((x-X0)*K,(Z1-z)*K) for x,z in pts],fill=255); m=np.asarray(m.filter(ImageFilter.GaussianBlur(5)))>127
    yy,xx=np.nonzero(m); z=Z1-yy/K; t=np.clip((z-z0)/(z1-z0),0,1)[:,None]; c=np.asarray(c0)*(1-t)+np.asarray(c1 if c1 is not None else c0)*t; img[yy,xx]=c*sh*(1+0.06*(rng.random((len(yy),1))-.5))
far=.62
poly([(-.20,1.6),(.10,1.6),(.05,1.1),(-.12,.95),(-.28,1.0)],C['leg_upper'],sh=far); poly([(.02,1.12),(-.05,.90),(-.36,.55),(-.48,.38),(-.60,.42),(-.40,.75),(-.22,1.02)],C['leg_lower'],sh=far); poly([(-.60,.45),(-.47,.36),(-.36,.10),(-.50,.05)],C['foot'],sh=far); poly([(-.54,.09),(-.34,.12),(-.02,.03),(-.02,0),(-.54,0)],C['foot'],sh=far)
x,y=px(XY[...,0],XY[...,1]); img[y.ravel(),x.ravel()]=col.reshape(-1,3)
thigh=[(-.30,1.72),(-.10,1.86),(.18,1.86),(.36,1.60),(.44,1.18),(.40,.98),(.24,.90),(.05,1.05),(-.12,1.25)]
poly(thigh,C['leg_lower'],C['leg_upper'],0.95,1.45)
for s0,x0,l in ((.12,-.12,.15),(.26,-.05,.14),(.40,.03,.10)):
    z=1.70-.67*s0; poly([(x0-l/2,z-.02),(x0+l/2,z+.035),(x0+l/2,z+.055),(x0-l/2,z+.012)],C['bar'],sh=.95)
for z,l in ((1.80,.10),): poly([(-.02,1.88),(.06,1.88),(.03,1.52),(-.01,1.50)],C['bar'],sh=.95)
poly([(.42,1.10),(.41,.92),(.20,.58),(.11,.36),(-.03,.36),(-.05,.56),(.06,.84),(.20,1.02)],C['foot'],C['leg_lower'],.38,.85); poly([(-.03,.45),(.11,.42),(.21,.10),(.05,.05)],C['foot'],C['foot']*1.12,.1,.4); poly([(.0,.09),(.22,.13),(.50,.05),(.56,.0),(.0,.0)],C['foot'])
poly([(.50,.05),(.58,.03),(.60,-.0),(.50,.0)],C['claw_toe'])
poly([(1.36,1.52),(1.22,1.52),(1.02,1.22),(1.10,1.16),(1.30,1.36)],C['arm_upper'],sh=.95); poly([(1.02,1.24),(1.10,1.13),(1.30,1.02),(1.33,1.09)],C['arm_lower']); poly([(1.30,1.11),(1.29,1.01),(1.42,.90),(1.47,.97)],C['hand']); poly([(1.41,.95),(1.47,.95),(1.55,.86),(1.52,.80),(1.49,.87)],C['claw_hand'])
hd=[(2.17,2.23),(2.34,2.235),(2.44,2.30),(2.52,2.275),(2.70,2.21),(2.86,2.15),(2.92,2.08),(2.90,2.00),(2.80,1.925),(2.45,1.885),(2.24,1.87)]
poly(hd,C['throat'],C['snout_side'],1.90,2.05); poly([(2.17,2.23),(2.34,2.235),(2.44,2.30),(2.52,2.275),(2.70,2.21),(2.86,2.15),(2.70,2.17),(2.45,2.205),(2.2,2.17)],C['head_top']); poly([(2.36,2.235),(2.44,2.305),(2.50,2.285),(2.49,2.23)],C['crest_horn']); poly([(2.40,2.275),(2.44,2.308),(2.50,2.288),(2.47,2.288)],C['crest_edge'])
poly([(2.80,2.12),(2.80,2.10),(2.50,2.125),(2.40,2.11),(2.20,2.05),(2.10,2.0),(2.12,2.06),(2.36,2.15),(2.45,2.165)],C['eye_stripe']); poly([(2.50,2.19),(2.64,2.17),(2.62,2.12),(2.50,2.13)],C['patch_before_eye'])
for x in np.linspace(2.34,2.84,7): poly([(x-.006,2.01),(x+.006,2.01),(x+.006,1.955),(x-.006,1.955)],C['lip_bar'])
o=Image.fromarray((np.clip(img,0,1)*255).astype('uint8')); d=ImageDraw.Draw(o)
q=lambda x,z:((x-X0)*K,(Z1-z)*K)
e=q(2.43,2.165); d.ellipse([e[0]-6,e[1]-5,e[0]+6,e[1]+5],fill=tuple((C['iris']*255).astype(int))); d.ellipse([e[0]-2,e[1]-2,e[0]+2,e[1]+2],fill=(4,4,4)); d.line([q(2.30,1.985),q(2.90,2.035)],fill=(60,40,30),width=2)
o=o.filter(ImageFilter.GaussianBlur(.8)); o.save(B+'work_surface/pattern_sketch.png'); print(o.size)
sw=Image.new('RGB',(1500,60*((len(C)+9)//10)),'white'); dd=ImageDraw.Draw(sw)
for i,(n,c) in enumerate(C.items()): x,y=(i%10)*150,(i//10)*60; dd.rectangle([x,y,x+149,y+42],fill=tuple((c*255).astype(int))); dd.text((x+3,y+45),n,fill=(0,0,0))
sw.save(B+'work_surface/swatches.png')
