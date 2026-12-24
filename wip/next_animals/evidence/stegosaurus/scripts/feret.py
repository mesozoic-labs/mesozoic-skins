import numpy as np,sys
from scipy.spatial import ConvexHull
from scipy.spatial.distance import cdist
W=sys.argv[1]
c=np.load(W+'/cloud_raw.npy').astype(np.float64); l=np.load(W+'/cloud_lab.npy'); rows=np.load(W+'/comp_rows.npy')
rank2lab=rows[:,1].astype(int)
def feret(p):
    h=p[ConvexHull(p).vertices]
    if len(h)>3000: h=h[::len(h)//3000+1]
    D=cdist(h,h); k=np.unravel_index(D.argmax(),D.shape); return D[k],h[k[0]],h[k[1]]
tab={5:('femur R',868),27:('femur L',857),6:('tibia R',498),20:('tibia L',495),37:('pubis R',791),34:('pubis L',783),51:('ischium ?',450),55:('ischium ?',450),23:('scapcor L',None),14:('scap R',None),19:('humerus R',450),21:('humerus L(copy)',450),43:('ulna R',412),66:('ulna L(copy)',412),59:('radius R',312),80:('radius L(copy)',312),2:('plate13',785),
 4:('plate12?',535),7:('plate15?',536),9:('plate14?',None),10:('plate11?',None),12:('plate10?',490),13:('plate9?',463),16:('plate16?',382),18:('plate8?',352),38:('plate17?',None),39:('plate7?',258),76:('spike',380),79:('spike',375),93:('spike',345),98:('spike',351)}
for r,(n,m) in tab.items():
    p=c[l==rank2lab[r]]; L,a,b=feret(p)
    print(f'{r:3d} {n:16s} n={len(p):6d} feret {L:.5f}  ->', f'{m/L:.0f} mm/unit' if m else '', a.round(4),b.round(4))
