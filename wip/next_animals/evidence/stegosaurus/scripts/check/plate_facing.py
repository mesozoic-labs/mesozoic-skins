# compares the pack's plate outlines (front = +x) with Galton 2020 Fig. 7B (left side view, front = left), sizes made equal
import numpy as np, json
from scipy import ndimage as ndi
from skimage import measure
from skimage.measure import points_in_poly
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
lab=np.load(B+'work_check/c98/gal_lab.npy'); S=json.load(open(B+'skeleton.json'))['outlines']
def poly(i): c=max(measure.find_contours(np.pad((lab==i),2).astype(float),.5),key=len); return np.c_[-c[:,1],-c[:,0]]
def area(P): x,y=P[:,0],P[:,1]; return abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))/2
def cent(P): 
    x,y=P[:,0],P[:,1]; c=x*np.roll(y,-1)-np.roll(x,-1)*y; A=c.sum()/2; return np.array([((x+np.roll(x,-1))*c).sum(),((y+np.roll(y,-1))*c).sum()])/(6*A)
def norm(P): P=P-cent(P); return P*np.sqrt(1e4/area(P))
g=np.arange(-95,96,2.5); X,Y=np.meshgrid(g,g); G=np.c_[X.ravel(),Y.ravel()]
def ins(P): return points_in_poly(G,P)
ids={5:4,6:14,7:15,8:3,9:31,10:29,11:30,12:28,13:39,15:49,16:38,17:64,18:7,19:82}
# ids from the list of the first script; plate 15 and small ones by position
ob=ndi.find_objects(lab); 
def byx(x0,x1): return [i+1 for i,o in enumerate(ob) if o and o[1].start==x0 and o[1].stop==x1][0]
ids={7:byx(590,689),8:byx(753,898),9:byx(9,206),10:byx(237,479),11:byx(495,738),12:byx(757,1003),13:byx(11,351),15:byx(330,1009) if False else None,16:byx(50,290),17:byx(285,452) if False else None}
for n,i in ids.items():
    if i is None: continue
    P=norm(np.array(S['plate_%02d_side'%n]['points'],float)); Q=ins(norm(poly(i))); R=[]
    for mir in (1,-1):
        for a in range(-60,61,4):
            t=np.radians(a); T=ins((P*[mir,1])@np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])); R.append((round((T&Q).sum()/(T|Q).sum(),3),a,mir))
    print('plate',n,'same way round: best',max(q for q in R if q[2]==1),' turned round: best',max(q for q in R if q[2]==-1))
