import json,numpy as np
from common import M, O
import ol_rest as r, ol_trail as t
W="/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/"
R1=lambda p,n=1: [[round(float(a),n) for a in q] for q in p]
# 1 side view of a jetting octopus
p=np.array(json.load(open(W+'ol/huf1A.json'))); eye=np.array([200.0,463.0]); tip=np.array([264.0,27.0]); s=112.0/np.hypot(*(eye-tip)); a=(eye-tip)/np.hypot(*(eye-tip)); a=np.array([0.0,1.0]); 
side=np.c_[(p[:,1]-eye[1])*s,(p[:,0]-eye[0])*s]
O('jet_side_silhouette','huffard2006','Fig. 1A (Hapalochlaena lunulata jetting, drawn from a film frame)','no scale bar; scaled so that mantle end to eye is 112 mm (0.254 mm per pixel at 500 dpi)',R1(side),'estimated','side view, origin at the eye, x toward the arms, second number is z (up = back). The back is a straight line, the belly bulges, the mantle ends in a small point, the arm tips are rolled in. Outer edge of the ink line. The small bump at x about 0 to 20, z -45 is the funnel. Overlay: work/ol/huf1A_trace.png')
O('jet_side_funnel','huffard2006','Fig. 1A','as jet_side_silhouette',R1(np.c_[(np.array([429,484])-eye[1])*s,(np.array([131,101])-eye[0])*s]),'estimated','middle line of the free funnel from root to mouth: about 29 degrees below the body axis')
# 2 resting
for n,v in dict(head=r.awake_head,mantle_full=r.awake_mantle_full,mantle_edge_full=r.awake_edge_full,mantle_emptied=r.awake_mantle_small,mantle_edge_emptied=r.awake_edge_small,pupil=r.awake_pupil).items():
    q=np.array(v,float); O('rest_awake_'+n,'pophale2023','supplementary video 2, 11.40 s (full) and 11.03 s (emptied)','printed 1 cm bar = 203 pixels',R1(np.c_[(q[:,0]-1010)/20.3,(150-q[:,1])/20.3]),'measured','side view of an awake Octopus laqueus at rest, origin at the pupil, x toward the arms, second number is z. Millimetres by the bar in the film; the text of the paper gives about half this size, so use ratios. Width of the mantle in this view 25.4 mm')
for n,v in dict(mantle=r.asleep_mantle,far_eye=r.asleep_far_eye,near_eye=r.asleep_near_eye,pupil_slit=r.asleep_slit).items():
    q=np.array(v,float); O('rest_asleep_'+n,'pophale2023','supplementary video 1, 3.16 s','printed 1 cm bar = 239 pixels',R1(np.c_[(q[:,0]-1600)/23.9,(700-q[:,1])/23.9]),'measured','side view of a sleeping Octopus laqueus, origin beside the pupil, x toward the arms, second number is z; the size is as doubtful as in rest_awake_*')
# 3 trailing arms
T=json.load(open(W+'ol/trail_num.json')); sc=188.0/803.0
for k,v in T.items():
    O('trail_arm_'+k,'bluecrab2025','supplementary video S2, picture at 15.75 s','no scale bar; scaled so that the longest arm is 188 mm from the head to its tip (0.234 mm per pixel)',R1(np.array(v['line'])*sc),'estimated','middle line of one arm of a jetting Octopus vulgaris of 1.6 kg seen from behind and above; origin at the head, x along the bundle of arms, second number is y (to the animal\'s left if its back faces the camera). The first part of the arm is hidden in the web. Arms A6 and A7 look short because they point away from the camera or lie lower. The shape is measured, the size is chosen')
# 4 arm swimming
K=json.load(open(W+'kaz/arms.json'))['arms']
def rot(line,deg): a=np.radians(deg); q=np.array(line); return np.c_[q[:,0]*np.cos(a)+q[:,1]*np.sin(a),-q[:,0]*np.sin(a)+q[:,1]*np.cos(a)]
for f,name,deg,note in (('d','armswim_open',0,'arms wide open, looking almost along the body axis at the mouth. Axes of the printed view (right, up); which arm is the back pair cannot be read, so turn the star as you like'),('h','armswim_power',-168,'early in the closing stroke, seen from the side and behind. x points away from the direction of travel (toward the trailing arms), second number across it'),('j','armswim_closed',-157,'end of the closing stroke: a trailing bundle, x along the bundle')):
    for k,v in K[f].items():
        if f=='h' and k=='3': continue
        q=rot(v['line'],deg); O(f'{name}_arm{k}','kazakidi2015',f'Fig. 2 {f}, 3D plot','printed axes, 2.20 pixels per mm; equal axes checked',R1(q[::2] if len(q)>60 else q),'measured','projected middle line of arm '+k+' (numbered clockwise as in the paper) of a 180 g Octopus vulgaris; its arms are about as long as those of Keuppia, so the millimetres can be used as they are. '+note)
# 5 crawling
c=np.array([(107,90),(133,128),(162,140),(218,138),(200,112),(173,99),(153,103),(160,116)],float)
O('crawl_arm_back_line','katija2025','Fig. 4a, crawling arm at t = -18 s','printed 50 mm bar, 0.532 mm per pixel',R1(np.c_[(c[:,0]-107)*0.532,(90-c[:,1])*0.532]),'measured','back line of one crawling arm of Muusoctopus robustus seen from above, from near the body to the tip; axes of the printed view (right, up). The foot is the point farthest right; beyond it the arm turns back in a loose curl. The arm is about 15 mm thick')
L=json.load(open(W+'bartol3_cycle.json')); 
LT=[[0,1.000,.71,8.1,21.9],[.05,.998,.76,8.2,22.2],[.10,.990,.86,8.2,22.2],[.15,.979,1.00,8.2,22.3],[.20,.967,1.14,8.2,22.2],[.25,.956,1.24,8.3,22.1],[.30,.946,1.31,8.5,21.8],[.35,.940,1.33,8.5,21.5],[.40,.936,1.30,8.5,21.4],[.45,.933,1.23,8.6,21.6],[.50,.931,1.13,8.5,22.3],[.55,.933,1.04,8.2,24.2],[.60,.940,.96,7.7,25.3],[.65,.949,.88,7.3,25.2],[.70,.959,.81,7.1,24.1],[.75,.968,.75,7.0,23.0],[.80,.975,.70,7.1,21.3],[.85,.981,.67,7.0,19.7],[.90,.989,.64,6.9,19.1],[.95,.996,.64,6.9,19.9],[1.0,.999,.65,7.0,20.6]]
M('lolli_cycle_table','mean jet cycle of a slow finned squid: phase (0 = mantle widest), mantle width, speed as a share of the mean, angle of the mantle, angle of the arms above the horizontal',LT,'share; share; degrees; degrees','Lolliguncula brevis, 4.4 cm, 6 cm/s, tail first','bartol2001','Fig. 3','estimated','the printed curves traced from the PDF page and averaged over the jets of 2 s; overlay checked','the contraction fills 50 % of the cycle; the body tips by +/- 0.9 degrees, highest at phase 0.45')
