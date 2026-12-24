import numpy as np, json, math
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage import measure
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
I=B+'papers/mateus2011_tracks/img/'
def outline(im,thr=246,tol=2.0,close=5):
    a=np.asarray(im).astype(int); m=a<thr; m=ndi.binary_closing(np.pad(m,20),iterations=close)[20:-20,20:-20]; m=ndi.binary_fill_holes(m); m=ndi.binary_opening(m,iterations=4)
    lab,n=ndi.label(m); k=np.argmax(ndi.sum(m,lab,range(1,n+1)))+1; m=lab==k
    c=max(measure.find_contours(np.pad(m,2).astype(float),0.5),key=len)-2
    p=measure.approximate_polygon(c,tol)[:-1]; return [(x,y) for y,x in p]
def over(im,P,out,z=2):
    o=im.convert('RGB').resize((im.width*z,im.height*z)); d=ImageDraw.Draw(o); q=[(x*z,y*z) for x,y in P]; d.line(q+q[:1],fill=(255,40,30),width=4); 
    for x,y in q: d.ellipse((x-4,y-4,x+4,y+4),outline=(255,220,0))
    o.save(out)
res={}
# PBS2: raw photo, page shows it flipped top to bottom; 100 mm = 199 px at 250 dpi, photo is 150 dpi -> 119.4 px
raw=Image.open(I+'f-003.jpg').convert('L').transpose(Image.FLIP_TOP_BOTTOM)
P=outline(raw); over(raw,P,B+'work_surface/ov_pes.png'); s=119.4/100
xs=[p[0] for p in P]; ys=[p[1] for p in P]; cx=(min(xs)+max(xs))/2; y0=max(ys)
res['pes_PBS2']=[[round((y0-y)/s,1),round((x-cx)/s,1)] for x,y in P]
print('pes n',len(P),'length mm %.0f width %.0f'%((max(ys)-min(ys))/s,(max(xs)-min(xs))/s))
# hand casts: page 5 at 250 dpi
pg=Image.open(I+'pg-5.png').convert('L')
json.dump(res,open(B+'work_surface/outl_tracks.json','w'))
print(pg.size); pg.crop((60,250,1300,1250)).save(B+'work_surface/man.png')
# hand casts from the page crop man.png (origin 60,250): PBS5 = A, PBS6 = B1
c=pg.crop((60,250,1300,1250))
A=c.crop((340,30,915,405)); a=np.asarray(A).copy(); 
P5=outline(Image.fromarray(a),thr=243,tol=2.5); over(A,P5,B+'work_surface/ov_man5.png')
b=np.asarray(c.crop((95,470,640,880))).copy(); im6=Image.fromarray(b)
b1=c.crop((95,470,640,920)); q=np.asarray(b1).copy(); q[375:,20:90]=255; q[395:,400:]=255; b1=Image.fromarray(q)
P6=outline(b1,thr=243,tol=2.5); over(b1,P6,B+'work_surface/ov_man6.png')
s=113/100
def norm(P,flip):
    X=[p[0] for p in P]; Y=[p[1] for p in P]; cx=(min(X)+max(X))/2
    if flip: return [[round((y-min(Y))/s,1),round(-(x-cx)/s,1)] for x,y in P]
    return [[round((max(Y)-y)/s,1),round((x-cx)/s,1)] for x,y in P]
res['manus_PBS5']=norm(P5,False); res['manus_PBS6']=norm(P6,True)
for k in('manus_PBS5','manus_PBS6'):
    r=np.array(res[k]); print(k,len(r),'fore-aft %.0f width %.0f'%(np.ptp(r[:,0]),np.ptp(r[:,1])))
json.dump(res,open(B+'work_surface/outl_tracks.json','w'))
w=Image.open(B+'work_surface/ov_man5.png'); v=Image.open(B+'work_surface/ov_man6.png'); W=Image.new('RGB',(w.width+v.width+10,max(w.height,v.height)),'white'); W.paste(w,(0,0)); W.paste(v,(w.width+10,0)); W.save(B+'figures/overlay_deltapodus_manus_PBS5_PBS6.png')
Image.open(B+'work_surface/ov_pes.png').save(B+'figures/overlay_deltapodus_pes_PBS2.png')
