import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np; from mv_scan_common import *
P,f,R,rows=load()
tab={5:('femur R',868),27:('femur L',857),6:('tibia R',498),20:('tibia L',495),37:('pubis R',791),34:('pubis L',783),19:('humerus R',450),43:('ulna R',412),59:('radius R',312),2:('plate13',785),4:('plate12',535),7:('plate15',536),12:('plate10',490),13:('plate9',463),18:('plate8',352),76:('spike',380),79:('spike',375),93:('spike',345),98:('spike',351)}
for r,(n,m) in tab.items():
    L,a,b=feret(P[R==r]); print('%3d %-10s feret %.5f -> %.0f mm/unit'%(r,n,L,m/L))
