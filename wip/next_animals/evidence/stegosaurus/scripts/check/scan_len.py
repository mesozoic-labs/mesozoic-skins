# checker: greatest lengths of single scanned bones (1 file unit = 10 m assumed), against the printed tables of Maidment et al. 2015
import numpy as np, sys
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist, squareform
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; W=E+'papers/maidment2015/u3d/'
rows=np.load(W+'comp_rows.npy'); r2l=rows[:,1].astype(int); z=np.load(W+'mesh_welded.npz'); v,f,lab=z['v'],z['f'],z['lab']
c=np.load(W+'cloud_raw.npy').astype(float); l=np.load(W+'cloud_lab.npy')
def pts(r):
    L=r2l[list(rows[:,0].astype(int)).index(r)]; return np.vstack([v[lab==L],c[l==L]])*1e4
def maxlen(P):
    h=P[ConvexHull(P).vertices]; d=squareform(pdist(h)); i=np.unravel_index(d.argmax(),d.shape); return d.max()
def box(P):
    o=P.mean(0); w,e=np.linalg.eigh(np.cov((P-o).T)); q=(P-o)@e; return np.ptp(q,0)[::-1]
printed={'femur R':(5,868),'femur L':(27,857),'tibia+fibula R (498 with tarsals)':(6,498),'tibia+fibula L':(20,None),'humerus R':(19,450),'humerus L':(21,None),'ulna R':(43,412),'ulna L':(66,None),'radius R':(59,312),'radius L':(80,None),'scapula L+cor':(23,643),'scapula R':(14,645),'coracoid':(49,None),'ischium R':(51,450),'ischium L':(55,None),'pubis R':(37,None),'pubis L':(34,None),'hip block':(0,860),'skull':(11,None),'jaw':(28,None)}
for n,(r,p) in printed.items():
    P=pts(r); L=maxlen(P); print('%-36s rank %3d n %6d greatest %.0f box %s printed %s ratio %s'%(n,r,len(P),L,box(P).round(),p,'' if p is None else round(L/p,3)))
PL={1:194,2:179,3:167,4:157,5:104,6:90,7:39,8:18,9:13,10:12,11:10,12:4,13:2,14:9,15:7,16:16,17:38,18:77,19:97}; SP={'L1':76,'R1':79,'L2':98,'R2':93}
for n,r in list(PL.items())+list(SP.items()): P=pts(r); print(n,'greatest %.0f'%maxlen(P),'box',box(P).round())
