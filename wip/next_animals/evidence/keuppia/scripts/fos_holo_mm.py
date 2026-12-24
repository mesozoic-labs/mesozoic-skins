"""Holotype MSNM i26320a in animal millimetres (x to the arms, y to the animal's left, origin at the front of the buccal mass)."""
import sys,json; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from fos_tps import warp
from fos_drawing import D,A
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
MM=0.1388
O=warp([(645,512)])[0]
def mm(p): 
    q=warp(p); return np.c_[(O[1]-q[:,1])*MM,(O[0]-q[:,0])*MM]
def dens(p,n=200):
    p=np.array(p,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(0,s[-1],n); return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])]
def poly(name,closed=False): 
    p=D[name]+( [D[name][0]] if closed else []); return mm(dens(p,120))
if __name__=='__main__':
    b=poly('body'); tip=b[np.argmin(b[:,0])]; print('tip',tip)
    il=poly('imprint_left'); ir=poly('imprint_right'); ml=poly('muscle_left'); mr=poly('muscle_right')
    el=poly('eye_left',True); er=poly('eye_right',True); bm=poly('buccal_mass',True)
    for n,p in (('eye_left',el),('eye_right',er),('buccal',bm),('leaked_ink',poly('leaked_ink',True)),('ink_sac',poly('ink_sac',True)),('ink_duct',poly('ink_duct')),('blade_left',poly('blade_left',True)),('blade_right',poly('blade_right',True)),('patch_left',poly('patch_left')),('patch_right',poly('patch_right')),('gill_left',poly('gill_left',True)),('gill_right',poly('gill_right',True)),('longmuscle_left',poly('longmuscle_left')),('longmuscle_right',poly('longmuscle_right'))):
        print(f"{n:16s} x {p[:,0].min():7.1f}..{p[:,0].max():7.1f}  y {p[:,1].min():6.1f}..{p[:,1].max():6.1f}  size {np.ptp(p[:,0]):.1f} x {np.ptp(p[:,1]):.1f}  centre {np.mean([p[:,0].min(),p[:,0].max()]):.1f},{np.mean([p[:,1].min(),p[:,1].max()]):.1f}")
    # half widths along the body
    left=np.r_[b[b[:,1]>tip[1]],il]; right=np.r_[b[b[:,1]<=tip[1]],ir]
    left=left[np.argsort(left[:,0])]; right=right[np.argsort(right[:,0])]
    print('x from mouth, dist from tip, y left, y right, full width')
    for x in (-126,-124,-120,-116,-112,-108,-104,-100,-96,-92,-88,-84,-80,-76,-72,-68,-64,-60,-56,-52,-48,-44,-40,-36,-32,-28,-24,-20,-16,-12,-8,-4,0):
        yl=np.interp(x,left[:,0],left[:,1],left=np.nan,right=np.nan); yr=np.interp(x,right[:,0],right[:,1],left=np.nan,right=np.nan)
        print(f"{x:5d} {x-tip[0]:6.1f} {yl:6.1f} {yr:6.1f} {yl-yr:6.1f}")
    print('muscle inner', [ (round(float(np.interp(x,ml[::-1][:,0],ml[::-1][:,1])),1),round(float(np.interp(x,mr[::-1][:,0],mr[::-1][:,1])),1)) for x in (-4,-10,-20,-30,-40)])
