import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from scipy.spatial import ConvexHull; from scipy.spatial.distance import pdist,squareform
z=np.load(OUT+'straight0.npz'); V,F,vr,fr=z['V'],z['F'],z['vr'],z['fr']
def feret(P):
    h=P[ConvexHull(P).vertices]; D=squareform(pdist(h)); i,j=np.unravel_index(D.argmax(),D.shape); return D.max(),h[i],h[j]
P=V[vr==0]; R=P[P[:,1]<-150]; L=P[P[:,1]>150]
for nm,Q in (('ilium R',R),('ilium L',L)):
    d,a,b=feret(Q); print(nm,'%.0f'%d,np.round(a),np.round(b),'table 860 ->',round(d/860,3))
T={37:('pubis R',791),34:('pubis L',783),51:('ischium R',450),55:('ischium L',None),14:('scapula R',643),23:('scapula+coracoid L',None),49:('coracoid R',205),5:('femur R',868),27:('femur L',857),19:('humerus R',450),43:('ulna R',412),59:('radius R',312),47:('D1 rib?',None)}
for r,(n,t) in T.items():
    d,a,b=feret(V[vr==r]); print('%-20s %.0f table %s ratio %s'%(n,d,t,'%.3f'%(d/t) if t else '-'))
rib={'L':[1,64,73,65,56,62,58,75,61,71,72,89,103],'R':[126,86,81,50,48,None,46,42,60,63,78,69,88]}
tab={'L':[230,480,830,830,815,830,820,830,840,798,764,735,None],'R':[None,None,690,None,None,825,None,835,848,814,782,740,None]}
for s in 'LR':
    print('ribs',s,' '.join('D%d %.0f/%s'%(i+1,feret(V[vr==r])[0],tab[s][i]) for i,r in enumerate(rib[s]) if r is not None))
