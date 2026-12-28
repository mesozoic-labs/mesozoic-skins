import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
from draw_lib import *
o=np.array(O['MOR693_body_side_flesh']['points'],float)*1.038/1000; l=np.array(O['MOR693_line_of_the_vertebrae']['points'],float)*1.038/1000; lab=O['MOR693_line_of_the_vertebrae']['labels']
def ray(p,d):      # nearest crossing of the outline along d
    best=9
    for a,b in zip(o,np.roll(o,-1,0)):
        e=b-a; M=np.array([d,-e]).T
        if abs(np.linalg.det(M))<1e-12: continue
        t,u=np.linalg.solve(M,a-p)
        if t>0 and 0<=u<=1: best=min(best,t)
    return best
print('MOR 693 x 1.038: joint, above, below, sum; square to the line of the vertebrae')
for i in range(1,13):
    t=l[i-1]-l[i+1]; t/=np.hypot(*t); n=np.array([-t[1],t[0]]); n*=np.sign(n[1]); a,b=ray(l[i],n),ray(l[i],-n); print(lab[i],np.round(l[i]+[0,1.703],3),'slope %.0f'%math.degrees(math.atan2(t[1],t[0])),'above %.3f below %.3f sum %.3f'%(a,b,a+b))
print('this pack'); 
for q in NK: print(q['at'],q['x'],q['z'],q['axis_slope_deg'],q['above'],q['below'],'sum %.3f'%(q['above']+q['below']),'half width',q['half_width'])
print(R['neck']['how']); print(R['neck']['reason'])
