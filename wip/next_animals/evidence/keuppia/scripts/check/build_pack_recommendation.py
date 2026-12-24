# executed inside build_pack.py: everything the sculptor and the rigger build from
from recon import hw,hh,aw,ah,sd,ST
Rf,Rs,Rm=copy.deepcopy(F['recommendation']),copy.deepcopy(S['recommendation']),copy.deepcopy(M['recommendation'])
def relabel(o,living=False):
    if isinstance(o,dict):
        n={}
        for k,v in o.items():
            k={'basis':'label','status':'label','reason':'why'}.get(k,k); n[k]=relabel(v,living)
        if living and n.get('label')=='measured': n['label']='estimated'
        return n
    if isinstance(o,list):
        if living and len(o)==2 and o[0]=='measured' and isinstance(o[1],str): return ['estimated',o[1]]
        return [relabel(v,living) for v in o]
    return al(o) if isinstance(o,str) else o
def item(value,unit,label,why,rng=None,source=None):
    d=dict(value=value,unit=unit,label=label); 
    if rng is not None: d['range']=rng
    d['why']=why
    if source: d['source']=source
    return d
Q={}
Q['how_to_read']=dict(frame=E['about']['frame'],units='mm, degrees, seconds, grams, cm3 unless a table says otherwise',status='every block and every table carries a label: measured, estimated or chosen',
 neutral_pose='straight body on the x axis (z = 0 through the middle of every section), arms spread evenly in a slender cone, mantle at rest width 50 x 42 mm, animal axes. Sculpt, skin and rig in this pose',
 sign_of_angles='bend of the body line: positive = the mouth turns down toward the belly; fin angle: positive = up; funnel angle: below the +x axis')
Q['summary']='A small, firm, smooth-skinned octopus: 112 mm from the rear end to between the eyes, 128 mm to the mouth, arms 188 mm from the mouth, 316 mm in all with straight arms; living body 50 mm wide and 42 mm high, about 170 g on a scale. Eight arms of nearly equal length in four mirrored pairs round the mouth, two rows of small round suckers without rings, a short web, two shell blades hidden under the skin of the rear back, and small paired fins beside them as an inferred part that can be switched off.'
Q['lengths']=dict(columns=['what','value','unit','label','defensible range','basis'],rows=[
 ['rear end of the mantle to the middle between the eyes (ML)',112.3,'mm','measured',[109,116],'holotype photograph; 110.3 by the ruler beside it; published 112 (second-hand)'],
 ['rear end to the mouth',128.0,'mm','measured',[124,132],'holotype photograph; 125.3 by the ruler'],
 ['arm, mouth to tip',188.0,'mm','measured',[180,195],'mean of the four arms that reach a tip (I L 193.8, II L 186.8, III L 180.4, IV L 188.3); drawn lines laid over the photograph; 182.4 by the ruler'],
 ['whole animal, straight arms',316.0,'mm','estimated',[305,327],'128 + 188'],
 ['mantle width on the slab',62.6,'mm','measured',[60.8,64.5],'at x -88; 61 by the ruler'],
 ['mantle width in life',50.0,'mm','estimated',[43,63],'the flattened bag brought back to a round one with the same girth (144 mm); living octopuses would allow 51 to 63, so 50 is the slender end; 50 to 58 are equally defensible'],
 ['mantle height in life',42.0,'mm','chosen',[36,53],'0.84 of the width'],
 ['head width between the eye bulges',36.4,'mm','estimated',[33,43.3],'flattened 43.3 x 0.84'],
 ['head width over the eye bulges',42.0,'mm','estimated',[40,43.3],'two eyeballs of 15 mm, centres 26 mm apart, plus skin'],
 ['head height at the eyes',31.4,'mm','estimated',[28,37],'0.86 of the width'],
 ['arm width at the base',9.4,'mm','estimated',[8.6,10.0],'flattened 8.6 (20 to 40 mm from the mouth); published 10 (second-hand)'],
 ['eyeball',15.0,'mm','estimated',[14.0,15.6],'pressed capsules 14.2 and 15.6 mm long']])
# ---------------------------------------------------------------- stations
Q['stations']={}
Q['stations']['body']=dict(columns=['x','from the rear end','half width','half height','girth','half width on the slab (flattened)'],rows=R['body_rows'],label='estimated',note='ellipses centred on z = 0. Living half width = flattened half width x 0.79 on the mantle and x 0.84 on the head; half height 0.84 of the half width, rising to round at the mouth. Read between the rows with a smooth curve; the last row is the plane of the arm bases')
arm_rows=[[a,round(b/188,3),c,d] for _,b,c,d in Rf['arms']['stations']['rows'] for a in [b]]
Q['stations']['arm']=dict(columns=['mm from the mouth','share of the arm','width','height without suckers'],rows=arm_rows,label='estimated',note='even for the first quarter, then a fast fall to half the width at half the length, then a long thin tip: no straight cone. Flattened widths of the holotype (from the drawing) x 1.0; height 0.95 of the width after living octopuses. Same table for all eight arms; let single arms differ by up to 4 % in length (I 194, II 187, III 182, IV 188)')
Q['stations']['funnel']=dict(columns=['x','y','z','width','height'],rows=[[-52,0,-7.5,19,10],[-43,0,-9.5,17,10],[-34,0,-12.8,15,9.5],[-24,0,-16.5,12,9.5],[-14.5,0,-20,9,9]],label='chosen',note='the first two rows lie inside the mantle; the tube leaves the mantle opening at x -34 and is free for 20.8 mm (range 13 to 34); wall 0.9 mm; rounded lip 0.8 to 1.0 mm')
fo=np.array(E['outlines']['recommended_fin_left_top_view']['points']); mid=np.array([-112.25,16.7]); tip=fo[fo[:,1].argmax()]
def chord(y):
    c=[]
    for a,b in zip(fo[:-1],fo[1:]):
        if (a[1]-y)*(b[1]-y)<=0 and a[1]!=b[1]: c.append(a[0]+(y-a[1])/(b[1]-a[1])*(b[0]-a[0]))
    return min(c),max(c)
fr=[[0.0,'-122.0 (y 13.2, z 5.6)','-102.5 (y 20.2, z 8.9)',16.7,7.25,20.7,3.0]]
for f,t in ((0.25,2.4),(0.45,1.95),(0.5,1.8),(0.75,1.1),(0.9,0.7)):
    y=mid[1]+f*(tip[1]-mid[1]); a,b=chord(y); fr.append([f,round(a,1),round(b,1),round(y,1),round(7.25+f*(tip[1]-mid[1])*np.tan(np.radians(10)),1),round(b-a,1),t])
fr.append([1.0,round(float(tip[0]),1),round(float(tip[0]),1),round(float(tip[1]),1),round(7.25+(tip[1]-mid[1])*np.tan(np.radians(10)),1),0.0,0.4])
Q['stations']['fin_left']=dict(columns=['share of the length','rear edge x','front edge x','y','z of the middle line (fin raised 10 deg)','breadth along x','thickness'],rows=fr,label='chosen',note='mean outline of both fins of Palaeoctopus x 1.5, thickness after living finned octopuses. Mirror y for the right fin. The outline itself is outlines.recommended_fin_left_top_view')
DEP={'A':26,'B':28,'C':28,'D':26,'E':20}; BET={'A':'I left - I right','B':'I - II','C':'II - III','D':'III - IV','E':'IV left - IV right'}
Q['stations']['web']=dict(columns=['sector','between arms','mm from the mouth to the middle of the edge','mm from the mouth where the edge meets the arm'],rows=[[k,BET[k],d,round(1.3*d,1)] for k,d in DEP.items()],label='chosen',note='range 15 to 40 mm. 0.15 of the arm length as in Palaeoctopus. Edge a hollow curve; from the point where it meets the arm a low skin crest (0.8 mm) runs on along the arm and fades at half the arm. Thickness 1.0 mm at the arms, 0.6 half way, 0.35 near the edge, border 0.5 mm. No web tissue is preserved: between the arms of the holotype lies bare rock from 24 to 43 mm outward')
# ---------------------------------------------------------------- joints
Q['joints']={}
bj=[['root','-',-40.0,0,0,'free: position and turning of the whole animal','1.6 mm behind the centre of mass (x -38.4 with trailing arms); turns with the front of the mantle'],
 ['neck_rear','root',-40.0,0,0,16.0,'turns the head part against the mantle'],['neck_mid','neck_rear',-24.0,0,0,16.0,'eyes hang on this piece'],['neck_front','neck_mid',-8.0,0,0,8.0,'turns the arm crown'],['crown','neck_front',0.0,0,0,0.0,'end of the chain: the eight arm bases are its children'],
 ['mantle_1','root',-60.0,0,0,28.0,'20 mm behind the root'],['mantle_2','mantle_1',-88.0,0,0,25.0,'widest place'],['mantle_3','mantle_2',-113.0,0,0,15.0,'the fins hang on this piece'],['mantle_end','mantle_3',-128.0,0,0,0.0,'end point, no joint']]
Q['joints']['body']=dict(columns=['name','parent','x','y','z','length to the next one','what'],rows=bj,label='chosen',note='pieces 15 + 25 + 28 + 20 + 16 + 16 + 8 = 128 mm. The squeeze of the mantle is a scale (or shape key) of width and height: full from x -120 to -40, fading to nothing at x -24 and at x -128')
Q['joints']['others']=dict(columns=['name','parent','x','y (left; mirror for the right)','z','what'],rows=[
 ['eye','neck_mid',-15.6,13.0,8.0,'centre of the eyeball; looks sideways and 10 deg up; the slit of the pupil stays level when the body tilts'],
 ['funnel_1','neck_rear',-34.0,0.0,-12.8,'where the tube leaves the mantle; 10.7 mm to the next'],['funnel_2','funnel_1',-24.0,0.0,-16.5,'10.1 mm to the tip'],['funnel_tip','funnel_2',-14.5,0.0,-20.0,'end point; the mouth of the funnel opens and closes by scaling'],
 ['fin_root','mantle_3',-112.25,16.7,7.25,'hinge along the root line from (-102.5, 20.2, 8.9) to (-122, 13.2, 5.6); 28 deg up the side'],['fin_tip','fin_root',round(float(mid[0]+0.45*(tip[0]-mid[0])),1),round(float(mid[1]+0.45*(tip[1]-mid[1])),1),round(7.25+0.45*(tip[1]-mid[1])*np.tan(np.radians(10)),1),'second hinge at 0.45 of the fin length (9 mm out); the inner part stays stiff']],label='chosen')
Q['joints']['arm']=dict(columns=['joint','mm from the mouth','share of the arm','length to the next joint','arm width','arm height','limit deg','smallest curl radius with all neighbours at the limit'],rows=R['arm_joint_rows'],label='chosen',note='14 joints per arm, the last piece ends at the tip, 188.0 mm. Pieces add up to 188.0. Spacing falls toward the tip so that curls stay round. Bend in any direction; suckers belong to the piece on which they sit')
AZ={'I':22.5,'II':67.5,'III':112.5,'IV':157.5}; ab=[]
for a,p in R['neutral'].items(): n,s=a.split('_'); ab.append([a,AZ[n]*(1 if s=='left' else -1),*[round(v,2) for v in p[0]]])
Q['joints']['arm_bases']=dict(columns=['arm','angle from the middle of the back, + to the left','x','y','z'],rows=ab,label='chosen',note='middle lines on a ring of 11.5 mm radius round the mouth; eight arms of 9.4 mm touch and melt together there, outer diameter 32 mm. The sucker side faces the middle axis of the cone, the back of the arm runs on into the skin of the head')
# ---------------------------------------------------------------- limits
Q['limits']=dict(columns=['joint','movement','limit','unit','label','why'],rows=[
 ['neck_front (x -8)','mouth down / up / sideways / roll',[60,10,14,8],'deg','chosen','poses need 60'],['neck_mid (x -24)','mouth down / up / sideways / roll',[40,10,13,6],'deg','chosen','poses need 35'],['neck_rear (x -40)','mouth down / up / sideways / roll',[35,10,13,6],'deg','chosen','poses need 30'],
 ['neck, all three together','mouth down / up / sideways / roll',[110,30,40,20],'deg','chosen','a resting Octopus laqueus shows about 120 deg between mouth and mantle (read off a film picture); the first version allowed 80, which left the mantle unconnected'],
 ['mantle_1, mantle_2, mantle_3','bend each way',[20,20,20],'deg','chosen','poses need 20 at x -88'],
 ['mantle','width and height factor',[0.80,1.10],'x 50 / x 42 mm','estimated','hard squid jets -28 / +9 %, octopus jets 0.80 of the widest'],['mantle','length factor',[0.97,1.05],'x 112','estimated','+1.6 to +4.7 % in filmed jets'],
 ['funnel_1 + funnel_2','down and back under the head / up / sideways',[130,15,90],'deg','chosen','head-first swimming bends the funnel back under the body'],['funnel mouth','share of the open area (9 mm wide)',[0.1,1.0],'-','estimated','0.07 to 0.52 cm in a 7.3 cm squid'],
 ['mantle opening','gape at the sides',[0,7],'mm','estimated','0.12 of the mantle width in a breathing octopus'],
 ['fin_root','up / down / folded back along the mantle',[45,45,80],'deg','chosen','small fins of squids and finned octopuses'],['fin_tip','up / down / twist',[45,45,25],'deg','chosen','as above'],
 ['arm joints 1 to 14','bend in any direction',[35,45,50,55,60,60,65,65,70,75,80,85,90,90],'deg','chosen','all together 925 deg = 2.6 turns; tightest curl radius about 2 arm widths, as in filmed defence curls'],['arm joints','twist per joint / whole arm',[12,120],'deg','chosen','turn of the outer half out of the plane of the near half: 4 to 43 deg in nine living arms'],
 ['arm pieces','stretch / shortening',[0.40,-0.25],'share','chosen','keep the volume: thickness x (1 + e)^-0.5. In the swim loop at most +-0.05'],
 ['eye','turn of the ball so that the slit stays level',80,'deg to either side','estimated','Budelmann & Young 1984, second-hand in hanke2019']],label='chosen')
Q['neutral_pose']=dict(angle_to_the_body_axis=[[0,24],[20,24],[60,16],[120,12],[188,17]],how='each piece lies at the angle read at its middle, in the plane through the body axis and the base of the arm',arms=R['neutral'],points='15 points per arm: joints 1 to 14 and the tip, [x, y, z]',reach_x=R['neutral_reach_x'],radius_at_the_tips=R['neutral_tip_radius'],free_gap_between_neighbours_at_the_joints=R['neutral_gap_between_arms'],label='chosen',why='keeps the arms clear of each other for skinning; not a natural pose')
# ---------------------------------------------------------------- parts
th=np.linspace(0,np.pi/2,7); op=[]
for t in th: x=-32-4*np.sin(t)**2; op.append([round(float(x),1),round(float(hw(x)*np.cos(t)),1),round(float(-hh(x)*np.sin(t)),1)])
Lop=2*sum(np.linalg.norm(np.diff(np.array(op),axis=0),axis=1))
Q['mantle']=dict(widest_at=item(-88,'mm (x), 40 mm from the rear end','measured','holotype photograph'),rear_end=item('broad and round: 14.8 mm half width 6 mm in front of the tip','','estimated','flattened outline x 0.79'),wall=item(3,'mm','chosen','not preserved; seen only at the lip',[2,4]),
 opening=dict(edge_left_half=op,columns=['x','y','z'],length_both_halves=round(float(Lop),1),label='chosen',range='40 to 73 mm along the curve',lip='1.0 mm thick, rounded',why='below and at the sides only, upper ends at half height behind the eyes; the back of head and mantle is one skin (seen in the fossils)'),
 no_neck_fold=item('no collar, no waist: the narrowest place (43.8 mm flattened, at x -24 to -20) is 0.70 of the widest (62.6)','','measured','outline of the holotype; head and mantle grown together on the back (donovan_fuchs2016)'))
Q['head']=dict(width_between_the_bulges=item(36.4,'mm','estimated','see lengths'),bulge=item(dict(across=18,highest_over_the_local_skin=5.9,highest_point=[-15.6,19.1,13.2],beyond_the_widest_half_width_of_the_head=2.8),'mm','estimated','ball of 15 mm plus 0.5 mm of skin at the centre (-15.6, 13, 8): 42 mm over both eyes against 36.4 mm beside them (corrected: the first version gave only the 2.8 mm, which is counted from the widest place of the head, not from the skin round the eye)',dict(beyond_the_widest_half_width_of_the_head=[2,4])),ears_horns=item('none','','chosen','horns over the eye exist only in bottom octopuses (Octopodidae)'))
ey=relabel(Rs['eye'],True); ey['ball']['range']=[14.0,15.6]; ey['bulge']=dict(Q['head']['bulge']); ey['pupil_outline']='outlines.pupil_recommended_day (mm)'
ey['when_the_head_tilts']=item('in rest_awake and crawl the head piece points 25 deg down: turn the balls back by that much so that the slit is level. In rest_asleep (20 deg down) do not: the slit of a sleeping octopus is narrow and slants','','estimated','an awake octopus keeps the pupil level (levy_hochner2017, pophale2023); asleep it is a slanted slit (pophale2023)'); Q['eyes']=ey
mo=relabel(Rs['mouth'],True); mo['beak']=item([10,8],'mm long x high, hidden','chosen','must fit into the mouth mass of 15.9 x 11.2 mm of the holotype; living octopuses would give 13 to 17 mm (corrected: first version 14)',[8,12]); mo['mouth_mass']=item([15.9,11.2],'mm long x wide, x -15.9 to 0, hidden','measured','drawing of the holotype laid over the photograph; 15.2 x 10.8 by the ruler'); Q['mouth']=mo
fu=relabel(Rs['funnel_and_mantle_opening']['funnel'],True); fu['value']['free_length']=20.8; fu['source']='stations.funnel; free part 0.148 (Tremoctopus), 0.12 to 0.31 (Callistoctopus), 0.28 x mantle length (O. bimaculoides)'; fu['total_length']=39.6; fu['label']='chosen'; fu['rest_direction']='20 deg below the body axis, on the middle line, tip toward the arms'; Q['funnel']=fu
ar=relabel(Rs['arm'],True); ar.pop('width',None); ar['one_arm_volume']=item(5.53,'cm3','estimated','from stations.arm'); ar['on_the_fossil']=dict(I_left=193.8,II_left=186.8,III_left=180.4,IV_left=188.3,IV_right='168.0 (tip curled)',III_right='158.9 (tip curled)',I_right='at least 109.6',II_right='at least 150.7',unit='mm from the mouth',label='measured'); ar['order_on_the_slab']='from the animal\'s left: III left, II left, IV left, IV right, I left, I right, II right, III right (the two ventral arms were pressed up between the dorsal ones)'; ar['different_lengths']=item('+-4 %: I 194, II 187, III 182, IV 188 mm','','chosen','so that they do not look copied; scale the whole joint table of that arm'); Q['arms']=ar
su=relabel(Rs['suckers'],True)
su['table']=dict(columns=['mm from the mouth','arm width','rim diameter D','spacing in the row','stalk: distance from the middle line of the arm, one row on each side','rim centre: distance from the middle line, one row on each side','suckers of the row up to here'],rows=[(list(r_[:4])+[0.0,0.0]+list(r_[6:]) if r_[0]==8 else r_) for r_ in R['sucker_table']],label='estimated',range='D +-30 %, spacing 1.0 to 1.8 x D',note='the first two suckers (8 and 12.3 mm) stand on the middle line, the two rows are fully apart from 17 mm on; use "positions" for every single sucker',why='one even curve through the published 5 mm at the base (second-hand), the cup-like arcs on the photograph (4.2 mm on average at 41 to 87 mm) and LI2011 (3.0 mm on a 7 mm strip). The first version gave smaller suckers beyond 45 mm because it trusted the circles of the drawing')
su['positions']=dict(columns=['row (1 toward the back of the animal, 2 toward the belly)','number','mm from the mouth','D','stalk: signed distance from the middle line of the arm (+ toward the back of the animal, - toward the belly)','rim centre: signed distance','rim above the arm'],rows=[[r_[0],r_[1],r_[2],r_[3],round((1 if r_[0]==1 else -1)*r_[4],3),round((1 if r_[0]==1 else -1)*r_[5],3),r_[6]] for r_ in R['sucker_rows']],label='estimated',note='every sucker of one 188 mm arm; the same list serves all eight arms (mirror left and right). The first two of each arm stand one behind the other so that the ring round the mouth has room')
su['count']=item([98,196],'per row, per arm','estimated','follows from sizes and spacing',[132,282],'living octopuses 103 to 302 per arm (amor2014, gonzalez2018, zheng2022)')
su['pitch_over_D']=item(1.2,'x D from sucker to sucker in one row','estimated','1.0 to 1.3 in the drawing, 1.8 in LI2011',[1.0,1.8]); su['largest_over_ML']=item(0.044,'of ML','estimated','4.9 of 112 mm; living bottom octopuses 0.05 to 0.145: the suckers of Keuppia are SMALL',[0.03,0.045])
su['fit']='rims reach at most 0.7 mm beyond the sides of the arm, only between 17 and 36 mm from the mouth; no two rims touch'; su.pop('size_table',None); su['rows']['note']=su['rows']['note'].replace('about 0.6 mm beyond','about 0.7 mm beyond'); su['two_rows']=item(2,'rows','measured','photograph of LI2011; Treatise 138: "biserial or alternating"'); Q['suckers']=su
Q['web']=dict(relabel(Rs['web'],True),table='stations.web')
fi=relabel(Rs['fins'],True); fi['bending']['source']='vecchione_young1997 Fig. 4C, D (core ends at 0.47 and 0.49 of the fin length in two finned deep-sea octopuses); crusts of Keuppia 7.5 to 9.6 mm long'
fi['decision']=item('small paired fins as a separate, switchable part with finished skin under them; about 6 to 4 for fins (own judgement)','','chosen','for: crusts read as fin cartilage in both species, family diagnosis with fins (2020), fins in Palaeoctopus. Against: "they didn\'t have these structures" (lead author 2009), the same crusts in the finless Styletoctopus, no fin outline in any Keuppia')
fi['size']=item(dict(root=20.7,length=20.1,span_over_both=72.9,area_each_mm2=208),'mm','chosen','fins of Palaeoctopus: length by body breadth x 1.46 to 1.5 = 18 to 23, by body length x 2.06 = 25 to 31',dict(length=[15,28],place_along_x='+-5 mm')); fi['held']='flat out to the sides, raised 10 deg; folded back only in the escape jet'; fi['table']='stations.fin_left'; Q['fins']=fi
def on_back(x,d):
    a,b=float(hw(x)),float(hh(x)); t=np.linspace(0,np.pi/2,2001); y,z=a*np.sin(t),b*np.cos(t); s=np.r_[0,np.cumsum(np.hypot(np.diff(y),np.diff(z)))]
    fl=float(np.interp(x,[r_[0] for r_ in R['body_rows']],[r_[5] for r_ in R['body_rows']])); k=min(d*s[-1]/fl,s[-1]); return [round(float(x),1),round(float(np.interp(k,s,y)),1),round(float(np.interp(k,s,z)),1)]
Q['shell_inside']=dict(blades=item(dict(length=[16.2,16.6],width=[9.0,8.2],gap_at_the_rear_tips=4.5,span=32,x=[-125.8,-112.7]),'mm (left, right), flattened','measured','holotype close-up with its ruler; outlines holotype_blade_left/right (corrected: 14.6 % smaller than in the first version)'),
 crusts=item(dict(length=[9.6,7.7],width=[7.7,7.9],x=[-123,-113],from_the_middle_line=[9.6,16.0]),'mm, flattened','measured','same picture; read by the authors as fin cartilage'),thickness=item(0.4,'mm','chosen','"flat, laminated"; no number found',[0.2,0.8]),
 place_in_the_living_body=dict(columns=['point (left side, mirror for the right)','x','y','z'],rows=[['rear tip of the blade',*on_back(-125.5,2.3)],['middle of the blade',*on_back(-119,8.5)],['inner edge of the crust',*on_back(-118,10)],['centre of the crust',*on_back(-118,12.8)],['outer edge of the crust',*on_back(-118,16)],['front outer end of the blade',*on_back(-113,14.5)]],label='estimated',why='flattened distances from the middle line laid along the curve of the living back; under 1 to 2 mm of skin and muscle'),effect_outside='none, except a slightly flatter and smoother back over the last 15 mm')
ins=relabel(Rf['inside_for_an_xray_picture']); Q['inside_for_an_xray_picture']=ins
v=dict(R['volumes_cm3']); v['eye_domes']=1.6; v['outer_volume']=195.7
Q['weight_and_water']=dict(volumes_cm3=v,on_a_scale=item(170,'g','estimated','outer volume 195.7 cm3 less 33 cm3 of water in the mantle, x 1.05',[95,245]),moving_with_its_water=item(204,'g','estimated','plus 33 cm3 of sea water x 1.03',[130,290]),density_of_flesh=item(1050,'kg/m3','estimated','soft parts of a squid 1.009 to 1.057 times as dense as the water around them (abstract only); no octopus was measured in an opened source',[1034,1083]),
 water_in_the_mantle=item([33,40,11],'cm3 at rest width, widest, narrowest in the swim loop','chosen','the mean jet needs 29 cm3',[35,55]),weight_in_water=item(0.017,'N = 1 % of its weight','estimated','0.9 to 5.4 % in living animals; 1 % is the light end and what the gentle loop can carry',[0.015,0.090]),centre_of_mass=dict(xyz=R['centre_of_mass'],when='body straight, arms trailing',label='estimated'),
 honest='no published weight of a Keuppia exists; living octopuses with the same mantle length weigh 95 to 620 g, mostly because their arms are longer and thicker')
# ---------------------------------------------------------------- surface
rel,chr_,col=Rs['skin_relief']['regions'],Rs['chromatophores']['regions'],Rs['colors']
CK=dict(mantle_end='mantle_end',over_the_shell_blades='back',mantle_back='back',mantle_side='side',mantle_belly='belly',mantle_opening_lip='belly',nape='back',head_top='head_top',eye_bulge='head_top',eye_ring='eye_ring',horns_over_eye=None,cheek='side',head_belly='belly',funnel='funnel',funnel_rim='funnel',arm_bases='arm_back',arm_back_near='arm_back',arm_back_far='arm_far_half',arm_side='arm_side',arm_tip='arm_tip',between_sucker_rows='sucker_side',sucker_stalk='sucker_stalk',web_outside='web_outside',web_inside='web_inside',web_edge='web_edge',fin_upper='fin_upper',fin_lower='fin_lower',fin_root='fin_upper',fin_edge='fin_upper',mouth_field='sucker_side',lips='lips')
DK=dict(over_the_shell_blades='mantle_back',nape='mantle_back',eye_bulge='head_top',cheek='mantle_side',head_belly='mantle_belly',mantle_opening_lip='mantle_belly',funnel_rim='funnel',arm_bases='arm_back_near',arm_side='arm_back_near',sucker_stalk='between_sucker_rows',web_edge='web_outside',fin_root='fin_upper',mouth_field='between_sucker_rows')
rows=[]
for k,z in rel.items():
    g=z['recommended_spacing_height_mm']; ck=CK[k]; d=chr_.get(k) or chr_.get(DK.get(k,''),{}); w=z['where']
    if k=='over_the_shell_blades': w='back of the mantle, x -128 to -113, 16 mm to each side of the middle line'
    rows.append([k,w,g[0] if g else None,g[1] if len(g)>1 else None,z['shape'],ck,col[ck]['value'] if ck else None,d.get('all_per_mm2'),d.get('dark_ones_seen_in_a_photo_per_mm2'),d.get('open_share')])
Q['surface_map']=dict(columns=['region','where','grain: spacing, height mm','wave: spacing, height mm','shape','colour name','colour sRGB','colour dots per mm2, all sizes','dark dots per mm2','share of the dots that is open'],rows=rows,label='chosen',note='everything after living octopuses; look "smooth and firm". x/ML = (x + 128) / 112. The numbers of the bumpy reef look are in the file surface.json only: not recommended')
Q['looks']=relabel(Rs['looks'],True); ch=relabel({k:v_ for k,v_ in Rs['chromatophores'].items() if k!='regions'},True); ch['sucker_rim_dots']='38 dots of 0.10 mm per mm2 on the outer edge of the rim, none on the dish'; ch['either_or']='use EITHER the average colours of the table (dots merged) OR a lighter skin between the dots plus the dots, never both: the dots would darken the skin twice'; Q['chromatophores']=ch
Q['colours']=dict(about=col['about'],columns=['name','sRGB','note','taken from'],rows=[[k,z['value'],z.get('note',''),al(z['source'])] for k,z in col.items() if isinstance(z,dict) and isinstance(z.get('value'),list)],label='chosen',other={k:relabel(z,True) for k,z in col.items() if isinstance(z,dict) and not isinstance(z.get('value'),list)})
Q['optics']=relabel(Rs['optics'],True)
# ---------------------------------------------------------------- motion
def mt(k): return relabel(copy.deepcopy(Rm[k]),True)
al_=mt('arms_in_the_loop'); al_['centre_lines_mean_jet']['lines']=R['loop_lines']; al_['centre_lines_mean_jet']['about']+='. Built again by the checker with exact piece lengths (0.2 % off at most)'; al_['centre_lines_mean_jet']['columns']='lines[arm][phase number][point 0 to 14] = [x, y, z]'
br=mt('breathing_at_rest'); br['label'].update({'filling takes 0.36 of a breath':['estimated','0.35 to 0.45 in a filmed Octopus laqueus (measured twice)'],'size asleep +/- 1.7 %':['estimated','3 to 4 % from full to emptied in the film']}) if isinstance(br.get('label'),dict) else None
br['asleep']=item(2.0,'s per breath, irregular','estimated','28 to 30 breaths in 60 s by the checker, 40 to 48 by the first count',[1.2,3.0])
eo=mt('every_joint_once_to_its_limits'); eo['steps']=[s.replace('mantle against crown: down 80, up 30','mantle against crown: down 110 (60 + 40 + 35, capped at 110), up 30') for s in eo['steps']]
mw=Rm['masses_and_water']
Q['motion']=dict(summary=al(Rm['summary']),conventions=mt('conventions'),which_motion_is_honest=mt('which_motion_is_honest'),loop=mt('loop'),jet_cycle_table=mt('jet_cycle_table'),fins=mt('fins'),arms_in_the_loop=al_,breathing_at_rest=br,every_joint_once_to_its_limits=eo,forces=dict(jet=relabel(mw['jet'],True),drag=relabel(mw['drag'],True),sinking_when_it_stops=dict(relabel(mw['sinking_when_it_stops'],True),label='estimated')),label='estimated',checked='force balance repeated by the checker with an own program (chk_jet_balance): 0.127 m/s, 1.53 mantle lengths per jet')
Q['motion']['fins']['note']='the fins themselves are an inference (about 6 to 4 for fins). In the cruise loop they beat once per jet; they are folded back only in the escape jet. If they are left out nothing else changes'
def rep(o,pairs):
    if isinstance(o,dict): return {k:rep(v_,pairs) for k,v_ in o.items()}
    if isinstance(o,list): return [rep(v_,pairs) for v_ in o]
    if isinstance(o,str):
        for a_,b_ in pairs: o=o.replace(a_,b_)
    return o
Q['motion']=rep(Q['motion'],[('against 14 to 85 mN of weight in water','against 15 to 90 mN of weight in water'),('Working code: scripts/mv_loop.py, function arm()','Working code: scripts/check/build_recon.py (corrected copy of scripts/mv_loop.py)')])
Q['motion']['forces']['jet']['note']='the checker\'s own balance gives 14.7 mN mean and 41 mN at the strongest moment'
# ---------------------------------------------------------------- poses
Q['poses']=dict(frames=dict(animal_axes='trail_full, trail_squeezed, escape_jet, umbrella_open, umbrella_closing, defence_jet',ground_axes='rest_awake, crawl, rest_asleep: x = heading, y = left, z above the ground, the mouth stands above 0,0'),points='each arm: 15 points (joints 1 to 14 and the tip), pieces of exactly the length of joints.arm; "bend_deg" = bend at each joint',label='chosen',note_on_the_ground='the underside of the arm touches the ground at z 0; where the sucker side faces down lift the arm by 0.6 x D (2 to 3 mm at the base) or press the suckers flat')
for k,p in R['poses'].items(): Q['poses'][k]=relabel(p,True)
Q['poses']['rest_awake']['evidence']='pupil 62 mm above the ground and about 53 mm above the arms (living octopuses: at least 1.25 mantle widths = 62 mm, so the pose sits a little low); the nape at 73 mm is the highest point, the domes of the eyes reach 70 mm; arms in loops, 126 x 140 mm (living Octopus vulgaris fold them tighter: 2.05 mantle widths = 103 mm)'
Q['poses']['rest_awake']['what']='head up, pupil a level bar, mantle sagging behind, breathing'
Q['poses']['rest_asleep']['evidence']='mantle flat on the ground, its upper outline 11 degrees lower at the head end; suckers outward; pupil a narrow slanted slit'
for k in ('rest_awake','crawl','rest_asleep'):
    b_=Q['poses'][k]['body']; b_['columns_of_body_joint_places']=['x along the straight body','x in the pose','y','z above the ground']; b_['label']='chosen'; b_['why']='one body line of fixed length (128 mm), so that head and mantle hang together (the first version drew the mantle as a loose ellipse)'
# ---------------------------------------------------------------- rest
se=relabel(Rs['setting'],True)
for c_ in se['company']:
    if c_['name'].startswith('Dorateuthis'): c_['size_mm']='inner shell (gladius) 112 on average, 40 to 241 (54 specimens, Rowe et al. 2024)'
Q['setting']=se; Q['size_effects']=relabel(Rs['size_effects'],True); Q['caption']='Seen in the fossils: eight arms with two rows of round suckers without rings or fringe, eyes about 15 mm wide, a muscular body, an ink sac, two shell blades with crusts read as fin cartilage. Inferred: the fins, the living thickness, the swimming. Taken from living octopuses: skin, colour, web, funnel and pupil. Nobody has seen Keuppia move.'
Q['hints_for_the_training_model']=[al(x).replace('the shape of fossils.json gives 0.20.','the shape of this pack gives 0.204 kg with the mantle water.') for x in Rm['hints_for_the_training_model']]; Q['which_living_group']=relabel(Rf['which_living_group'])
for g_ in Q['which_living_group']: g_['why']=g_['why'].replace('0.54 at the base and 0.36 at 48 mm','0.54 at the base and 0.42 at 48 mm')
Q['do_not']=[al(x) for x in Rm['do_not']]+['do not take 63 mm as the living width of the mantle: it is the width of the squashed fossil','do not start the arms 112 or 114 mm in front of the rear end: the mouth lies 128 mm from it','do not count the arm length of 202 mm from the mouth: it is counted from about the eyes; from the mouth it is 188 mm','do not put all arms into one flat plane','do not give it horny sucker rings, teeth, cirri, horns over the eyes, warts, a pointed rear end, a neck collar','do not show the fins as a fact']
Q['checks']=R['checks']
E['recommendation']=Q
