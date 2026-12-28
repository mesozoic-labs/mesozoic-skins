# Re-articulate USNM 4734 in side view from Gilmore's bone figures; each at the size given in his text.
import json, sys, numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
cfg=json.load(open(sys.argv[1])); out=sys.argv[2]
S=cfg.get('px_per_mm',2.0); X0,X1,Z0,Z1=cfg['window']; W=int((X1-X0)*S); H=int((Z1-Z0)*S)
can=np.ones((H,W,3))
def X(x): return (x-X0)*S
def Y(z): return (Z1-z)*S
for p in cfg['pieces']:
    im=Image.open(B+p['file']).convert('L'); x0,y0,x1,y1=p['crop']; im=im.crop((x0,y0,x1,y1))
    if p.get('poly'):
        m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon([(a-x0,b-y0) for a,b in p['poly']],fill=255); mask=np.asarray(m)>0
    else: mask=np.ones((im.height,im.width),bool)
    a=np.asarray(im).astype(float)/255; bg=np.percentile(a,85); ink=np.clip((bg-a)/bg*1.7,0,1)*mask
    fx=-1 if p.get('mirror') else 1
    ax,ay=p['anchor_px']; tx,tz=p['anchor_mm']; s=p['mm_per_px']; th=np.radians(p.get('rot',0))  # rot: counter-clockwise, front = right
    yy,xx=np.mgrid[0:H,0:W]; mx=X0+(xx+.5)/S-tx; mz=Z1-(yy+.5)/S-tz
    u=np.cos(th)*mx+np.sin(th)*mz; v=-np.sin(th)*mx+np.cos(th)*mz
    px=(fx*u/(s*p.get('sx',1))+ax-x0); py=(-v/s+ay-y0)
    ok=(px>=0)&(px<im.width-1)&(py>=0)&(py<im.height-1); ix=np.where(ok,px,0).astype(int); iy=np.where(ok,py,0).astype(int)
    # local mean over footprint
    from scipy.ndimage import uniform_filter
    k=max(1,int(round(1/(s*S)))); inks=uniform_filter(ink,k) if k>1 else ink
    al=np.where(ok,inks[iy,ix],0)*p.get('alpha',1); col=np.array(p['color'])/255.
    can*=1-al[...,None]*(1-col)
img=Image.fromarray((np.clip(can,0,1)*255).astype(np.uint8)); D=ImageDraw.Draw(img)
for l in cfg.get('lines',[]):
    P=[(X(a),Y(b)) for a,b in l['points']]; D.line(P+([P[0]] if l.get('closed') else []),fill=tuple(l['color']),width=l.get('width',2))
for x in range(int(np.ceil(X0/50)*50),int(X1)+1,50): D.line([(X(x),H-1),(X(x),H-(14 if x%100==0 else 7))],fill=(0,0,0)); 
for x in range(int(np.ceil(X0/100)*100),int(X1)+1,100): D.text((X(x)+2,H-26),str(x),fill=(0,0,0))
for z in range(int(np.ceil(Z0/50)*50),int(Z1)+1,50): D.line([(0,Y(z)),(14 if z%100==0 else 7,Y(z))],fill=(0,0,0)); D.text((16,Y(z)-6),str(z),fill=(0,0,0))
D.line([(X(0)-12,Y(0)),(X(0)+12,Y(0))],fill=(255,0,0),width=2); D.line([(X(0),Y(0)-12),(X(0),Y(0)+12)],fill=(255,0,0),width=2)
img.save(out); print(out,img.size)
