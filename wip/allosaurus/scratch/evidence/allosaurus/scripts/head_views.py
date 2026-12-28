import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from head_model import *
from PIL import Image, ImageDraw
F={x:flesh(x) for x in XS}
def curve(t,n=9):
    # tooth outline side view: base front/back, tip
    x,z=t['x'],t['z']; tx,_,tz=t['tip']; b=t['b']; k=.55 if t['f']>.75 else .8*t['f']
    bw=b*(1 if t['f']>.6 else .8 if t['f']>.35 else .6)
    s=np.linspace(0,1,n); front=[(x+bw/2+(tx-x-bw/2)*u**1.9, z+(tz-z)*u) for u in s]; back=[(x-bw/2+(tx-x+bw/2)*u**1.25, z+(tz-z)*u) for u in s[::-1]]
    return front+back
if __name__=='__main__':
    im=Image.open(B+'work_head/asm7.png').convert('RGB'); im=Image.blend(im,Image.new('RGB',im.size,'white'),.35); W,H=im.size; big=Image.new('RGB',(W,H+420),'white'); big.paste(im,(0,0)); im=big; D=ImageDraw.Draw(im)
    X=lambda x:(x+90)*3; Y=lambda z:(440-z)*3; L=lambda p,c,w=4,cl=False: D.line([(X(a),Y(b)) for a,b in (list(p)+[p[0]] if cl else p)],fill=c,width=w)
    d=json.load(open(B+'work_head/dig/closed2560.json')); 
    for k in ('skull_with_teeth','jaw_with_teeth'): L([(a*.81,b*.81) for a,b in d[k]],(170,170,170),2,True)
    top=[(x,max(p[1] for p in F[x])) for x in XS]; mid=[(x,F[x][0][1]) for x in XS]
    L(top,(255,0,0),5); L(mid,(255,150,150),3); L(CREST_FLESH,(255,0,0),5); L(CREST,(0,0,255),3)
    xs=list(range(655,256,-5)); L([(x,lip(x)) for x in xs if x>262]+[CORNER],(0,0,0),5)
    J=[x for x in range(640,-50,-10)]; L([(x,min(b for a,b in jaw(x))) for x in J],(255,0,0),5); L([(x,JB(x)) for x in J if x<=630],(255,120,120),2); L([(x,JE(x)) for x in range(343,630,4)],(0,120,0),3); L([(x,ZE(x)) for x in range(280,645,3)],(0,120,0),3)
    for t in UT: L(curve(t),(0,0,200),3,True)
    for t in LT: L(curve(t),(0,140,140),3,True)
    for k,(o,c) in {'eye':(EYE,(255,120,0))}.items():
        x,_,z=o['centre']
        for r in (o['ball']/2,o['ring_outer']/2,o['iris']/2,o['pupil']/2): D.ellipse([X(x-r),Y(z+r),X(x+r),Y(z-r)],outline=c,width=4)
    def oval(c,a,b,sl,col):
        th=np.linspace(0,2*np.pi,40); r=np.radians(sl); u=a/2*np.cos(th); v=b/2*np.sin(th); L([(c[0]-u_*np.cos(r)-v_*np.sin(r),c[2]+u_*np.sin(r)-v_*np.cos(r)) for u_,v_ in zip(u,v)],col,4,True)
    oval(NOS['centre'],NOS['long'],NOS['high'],NOS['slope'],(200,0,200)); oval(EAR['centre'],EAR['high'],EAR['wide'],80,(200,0,200))
    for p in (CORNER,(CONDYLE[0],CONDYLE[2]),(0,0)): D.ellipse([X(p[0])-9,Y(p[1])-9,X(p[0])+9,Y(p[1])+9],fill=(0,0,0))
    im.save(B+'work_head/view_side_full.png'); w=1500; im.resize((w,im.height*w//im.width)).save(B+'work_head/view_side.png'); print(im.size)
