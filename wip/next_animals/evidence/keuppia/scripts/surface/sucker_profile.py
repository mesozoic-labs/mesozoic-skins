"""sucker_profile.py: from the hand-traced lines (sucker2A_lines) make left/right averaged profiles r(depth) in mm. depth 0 = lower end of the funnel muscle, + = into the arm."""
import sys, numpy as np, json
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from sucker2A_lines import *
P=PX; Y0=1537.0
def side_split(L):
    # LUMEN runs left rim -> up -> roof -> right rim ; split at roof middle
    L=np.array(L,float); i=int(np.argmin(np.abs(L[:,0]-720)+1e4*(L[:,1]>700))); return L[:i+1],L[i:][::-1]
def prof(L,ys,ax):
    out=[]
    for y in ys:
        xs=[]
        for a,b in zip(L[:-1],L[1:]):
            if (a[1]-y)*(b[1]-y)<=0 and a[1]!=b[1]: xs.append(a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]))
        out.append(xs)
    return out
AX=720.0
lumL,lumR=side_split(LUMEN)
ys=np.arange(500,1571,1)
ac=np.array(ACET,float); 
def rmax(L,y,sgn):
    xs=prof(L,[y],AX)[0]; xs=[sgn*(x-AX) for x in xs]; return max(xs) if xs else np.nan
rows=[]
for y in list(range(500,1571,35)):
    a=rmax(lumL,y,-1); b=rmax(lumR,y,1); rows.append((round((Y0-y)/P,2),round(a/P,2) if a==a else None,round(b/P,2) if b==b else None))
print('lumen radius (depth, left, right) mm'); [print(r) for r in rows]
def mm(v): return round(v/P,2)
D=dict(acetabulum_outer_width=mm(1366-72),acetabulum_outer_height=mm(950-97),cavity_width=mm(1193-243),cavity_height=mm(803-490),roof_boss_width=mm(915-508),roof_boss_hang=mm(636-492),
 neck_width_min=mm(911-601),neck_width_mean=mm(((906-582)+(926-584)+(918-590)+(911-601))/4),neck_length=mm(1086-803),funnel_depth=mm(1537-1086),funnel_mouth_inner=mm(1240-350),funnel_outer_width=mm(1370-75),
 roof_thickness_side=mm(490-97),roof_thickness_centre=mm(636-110),side_wall=mm(((243-100)+(1303-1190))/2),funnel_wall_mid=mm(((289-75)+(1370-1165))/2),total_height=mm(1537-97))
print(json.dumps(D,indent=0))
# skin sleeve thickness on the left beside the funnel: between INF_L outer and SKIN_L at y=1300
print('skin beside funnel at y=1290', mm(75-36), 'rim lobe below muscle at least', mm(1674-1503))
