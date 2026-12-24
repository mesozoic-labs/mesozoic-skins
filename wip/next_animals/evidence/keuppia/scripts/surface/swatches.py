"""Swatches of the recommended colours and 12 x 12 mm patches of skin with the recommended dots (20 px per mm), painted on the base colour."""
import json, numpy as np
from PIL import Image, ImageDraw
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
R=json.load(open(K+'surface.json'))['recommendation']; C=R['colors']; rng=np.random.default_rng(3); B=C['skin_between_dots']['value']
im=Image.new('RGB',(1500,900),(26,104,146)); D=ImageDraw.Draw(im); i=0
for k,q in C.items():
    if isinstance(q,dict) and isinstance(q.get('value'),list):
        x=10+(i%9)*165; y=10+(i//9)*95; D.rectangle([x,y,x+155,y+62],fill=tuple(q['value'])); D.text((x+4,y+66),k,fill='white'); i+=1
lin=lambda c: np.where(np.array(c)/255<=.04045,np.array(c)/255/12.92,((np.array(c)/255+.055)/1.055)**2.4)
srgb=lambda l: np.where(l<=.0031308,12.92*l,1.055*np.clip(l,0,None)**(1/2.4)-.055)*255
kinds=[('yellow',.35,(.06,.12)),('orange',.30,(.06,.12)),('red_brown',.22,(.10,.20)),('dark_brown',.13,(.15,.30))]
def patch(base,n,openshare,mode='body',mm=12,px=40):
    H=mm*px; a=np.ones((H,H,3))*lin(base); yy,xx=np.mgrid[0:H,0:H]; N=int(n*mm*mm)
    for name,share,(lo,hi) in kinds:
        m=int(N*share); X=rng.uniform(0,H,m); Y=rng.uniform(0,H,m); op=rng.uniform(0,1,m)<openshare; fac=.6 if mode=='far' else 1
        if mode=='tip': r=np.where(op,rng.uniform(.03,.05,m),rng.uniform(.012,.020,m))/2*px
        else: r=np.where(op,rng.uniform(lo,hi,m)*fac,rng.uniform(.02,.04,m))/2*px
        for x,y,q in zip(X,Y,r):
            x0,x1,y0,y1=int(max(0,x-q-1)),int(min(H,x+q+2)),int(max(0,y-q-1)),int(min(H,y+q+2)); s=(xx[y0:y1,x0:x1]-x)**2+(yy[y0:y1,x0:x1]-y)**2<max(q,.6)**2
            a[y0:y1,x0:x1][s]=a[y0:y1,x0:x1][s]*.45+.55*lin(C['dots'][name])
    m=srgb(a.reshape(-1,3).mean(0)); b=a.reshape(H//2,2,H//2,2,3).mean((1,3)); return Image.fromarray(np.clip(srgb(b),0,255).astype('uint8')),np.round(m).astype(int)
y=430; tab=[('back','back',230,.6,'body'),('side','side',200,.4,'body'),('belly','belly',80,.1,'body'),('fin_upper, inner part','fin_upper',120,.4,'body'),('arm_far_half','arm_far_half',350,.5,'far'),('arm_tip','arm_tip',1400,.3,'tip')]
for j,(n,k,dn,o,mo) in enumerate(tab):
    p,m=patch(B[k],dn,o,mo); im.paste(p,(10+j*248,y)); D.text((12+j*248,y-14),n+', 12 x 12 mm',fill='white'); print(n,'mean of the patch',m,'wanted',C[k]['value'])
    im.paste(p.resize((40,40),Image.LANCZOS).resize((238,170),Image.BICUBIC),(10+j*248,y+250)); D.text((12+j*248,y+424),'the same from farther away',fill='white')
im.save(K+'figures/surface/recommended_colours_and_dots.png')
