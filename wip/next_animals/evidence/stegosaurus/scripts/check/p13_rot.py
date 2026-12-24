import numpy as np, json
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage import measure
from skimage.measure import points_in_poly
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
im=np.array(Image.open(B+'papers/check_galton2020/f7-000.png').convert('L')).astype(float); print(im.shape)
g=ndi.gaussian_filter(im,1.5); m=ndi.binary_fill_holes(g<200); lab,n=ndi.label(m); ob=ndi.find_objects(lab); A=ndi.sum(m,lab,range(1,n+1))
big=[(int(a),i+1,ob[i]) for i,a in enumerate(A) if a>1500]; big.sort(reverse=True)
for a,i,o in big[:22]: print(a,i,'x',o[1].start,o[1].stop,'y',o[0].start,o[0].stop)
np.save(B+'work_check/c98/gal_lab.npy',lab)
# scale bar B (500 mm): longest thin dark horizontal run between y 150 and 210
best=(0,0,0)
for y in range(150,215):
    r=(im[y]<110).astype(int); d=np.diff(np.r_[0,r,0]); a=np.where(d==1)[0]; b=np.where(d==-1)[0]
    if len(a): k=np.argmax(b-a); best=max(best,(b[k]-a[k],y,a[k]))
print('bar',best); s=500/best[0]
S=json.load(open(B+'skeleton.json'))['outlines']; ids={9:32,10:30,11:28,12:28,13:40,15:49,16:49}
def poly(i): c=max(measure.find_contours((lab==i).astype(float),.5),key=len); return np.c_[-c[:,1]*s,-c[:,0]*s]
def iou(P,Q,h=8):
    lo=np.minimum(P.min(0),Q.min(0)); hi=np.maximum(P.max(0),Q.max(0)); X,Y=np.meshgrid(np.arange(lo[0],hi[0],h),np.arange(lo[1],hi[1],h)); G=np.c_[X.ravel(),Y.ravel()]; a=points_in_poly(G,P); b=points_in_poly(G,Q); return (a&b).sum()/max((a|b).sum(),1)
cen=lambda P: np.array([ (P[:,0].max()+P[:,0].min())/2,(P[:,1].max()+P[:,1].min())/2])
def cm(P,h=6):
    X,Y=np.meshgrid(np.arange(P[:,0].min(),P[:,0].max(),h),np.arange(P[:,1].min(),P[:,1].max(),h)); G=np.c_[X.ravel(),Y.ravel()]; return G[points_in_poly(G,P)].mean(0)
labs=[(a,i,o) for a,i,o in big]; 
def match(n,i):
    P=np.array(S['plate_%02d_side'%n]['points'],float); G=poly(i); P0=P-cm(P); G0=G-cm(G); R=[]
    for mir in (1,-1):
        for a in range(-90,91,3):
            t=np.radians(a); Q=(P0*[mir,1])@np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]]); R.append((iou(Q,G0),a,mir))
    R.sort(reverse=True); print('plate',n,'galton size L x H %.0f x %.0f'%tuple(np.ptp(G,0)),'pack %.0f x %.0f'%tuple(np.ptp(P,0)),'best (overlap, degrees counter-clockwise from pack to Galton, mirror)',[(round(q[0],2),q[1],q[2]) for q in R[:4]]); return P0,G0,R[0]
for n,(x0,x1) in {13:(11,351),12:(757,1003),11:(495,738),10:(237,479),9:(9,206),16:(50,290)}.items():
    i=[i for a,i,o in labs if o[1].start==x0 and o[1].stop==x1][0]; r=match(n,i)
    if n==13: P0,G0,b=r
k=.6; W=Image.new('RGB',(1500,520),'white'); d=ImageDraw.Draw(W)
def draw(P,ox,col): d.line([tuple((ox-q[0]*k,270-q[1]*k)) for q in np.vstack([P,P[:1]])],fill=col,width=2)
draw(P0,250,'blue'); draw(G0,750,'red'); t=np.radians(b[1]); Q=(P0*[b[2],1])@np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]]); draw(G0,1250,'red'); draw(Q,1250,'blue')
d.text((120,10),'pack (photo of 2015, base down as printed), front = left',fill='blue'); d.text((620,10),'Galton 2020 Fig. 7B, front = left',fill='red'); d.text((1120,10),'pack turned by %d degrees'%b[1],fill='black'); W.save(B+'work_check/look/p13_rot.png')
