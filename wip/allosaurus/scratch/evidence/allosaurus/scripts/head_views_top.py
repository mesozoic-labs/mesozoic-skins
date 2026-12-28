import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from head_model import *
from PIL import Image, ImageDraw
F={x:flesh(x) for x in XS}; X0=[x for x in XS if x>-46]
wid=[(x,max(p[0] for p in F[x])) for x in XS]; bw=[(x,max(p[0] for p in S[x])) for x in X0]
jw=[(x,max([p[0] for p in jaw(x)] or [0])) for x in X0]
tipU=[(656,0),(655,9),(653,14)]
ridge=[(x,max(F[x],key=lambda p:p[1] if p[1]>200 else -1)) for x in X0]
crest=[(x,y) for x,(y,z) in ridge if 175<=x<=340]
ridgeb={x:next((p[0] for p in S[x][1:] if p[1]==max(q[1] for q in S[x][1:])),0) for x in X0}
# Gilmore Plate 4 fig 1: distance along roof t <- x
def t_roof(x): return float(np.interp(x,[22,150,171,342,652],[596,448,438,265,0]))
def t_cheek(x): return float(np.interp(x,[-25,0,36,84,120,156,192,240,276,400,652],[556,530,500,460,430,400,370,330,300,200,0]))
def drawG():
    im=Image.open(B+'work_head/g20/pl_176.png').convert('RGB').crop((380,200,2720,1500)); D=ImageDraw.Draw(im); s2=.2901
    P=lambda t,y:((2551-t/s2)-380,(838-y/s2)-200)
    for sg in (1,-1):
        D.line([P(t_cheek(x),sg*y) for x,y in wid if x>-46],fill=(255,0,0),width=7)
        D.line([P(t_cheek(x),sg*YW(x)) for x in range(652,-20,-4)],fill=(255,140,140),width=4)
        D.line([P(t_roof(x),sg*y) for x,y in ridgeb.items() if x>=160],fill=(0,0,255),width=6)
        for t in UT: D.ellipse([P(t_cheek(t['x']),sg*t['y'])[0]-9,P(0,sg*t['y'])[1]-9,P(t_cheek(t['x']),0)[0]+9,P(0,sg*t['y'])[1]+9],outline=(0,140,0),width=4)
    im.resize((1200,int(1300*1200/2340))).save(B+'work_head/view_top_G.png')
def drawM():
    s=2550/738; a=Image.open(B+'work_head/m76/pl2_300.png').convert('RGB'); k=3150/1250
    im=a.crop((int(40*k),int(70*k),int(1110*k),int(512*k))); D=ImageDraw.Draw(im)
    z=np.load(B+'work_head/m76/pl2A_mask.npz'); m=z['m']; ys,xs=np.where(m); tip=xs.min(); mid=np.mean([np.where(m[:,tip+q])[0].mean() for q in (12,20,30)]); mm=3.528*677/738.  # px per mm of USNM 4734
    f=738/677.; mm=3.528*f
    P=lambda x,y:(tip+(652-x)*mm,mid-y*mm)
    for sg in (1,-1):
        D.line([P(x,sg*y) for x,y in tipU+wid],fill=(255,0,0),width=7)
        D.line([P(x,sg*YW(x)) for x in range(652,-26,-4)],fill=(255,140,140),width=4)
        D.line([P(x,sg*y) for x,y in jw],fill=(0,150,150),width=4)
        D.line([P(x,sg*y) for x,y in ridgeb.items() if x>=160],fill=(0,0,255),width=6)
        for t in UT:
            c=P(t['x'],sg*t['y']); D.ellipse([c[0]-10,c[1]-10,c[0]+10,c[1]+10],outline=(0,140,0),width=4)
        for t in LT:
            c=P(t['x'],sg*t['y']); D.ellipse([c[0]-7,c[1]-7,c[0]+7,c[1]+7],outline=(200,120,0),width=4)
        e=EYE['centre']; c=P(e[0],sg*e[1]); r=EYE['ball']/2*mm; D.ellipse([c[0]-r,c[1]-r,c[0]+r,c[1]+r],outline=(255,120,0),width=5)
        for o in (NOS,EAR):
            c=P(o['centre'][0],sg*o['centre'][1]); D.ellipse([c[0]-16,c[1]-16,c[0]+16,c[1]+16],outline=(200,0,200),width=6)
    im.resize((1200,int(im.height*1200/im.width))).save(B+'work_head/view_top_M.png')
drawG(); drawM()
