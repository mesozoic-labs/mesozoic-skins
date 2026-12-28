# the recommended standing animal, from scripts/sk_recon.py
import sys, numpy as np
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
import sk_recon as R
r3=lambda p:[round(float(v),3) for v in p]
def part(d):
    H=R.H; J=R.J; at=lambda p:[round(float(p[0]),3),0.0,round(float(p[1]),3)]
    j=[]
    def jt(name,p,side,status,reason): j.append(dict(name=name,position=r3(p),side=side,status=status,reason=reason))
    mir='left side given; right side: y with the other sign'
    jt('hip',R.hip,mir,'estimated','height = sum of the leg; y half of the 0.24 m between the middles of the two hip sockets on the sacrum of USNM 4734 (Gilmore pl. 10: outer lips 360-366 mm apart, inner edges 126 mm)')
    jt('knee',R.knee,mir,'estimated','0.670 m from the hip: femur 770 less 52 mm (middle of the head below its top) less 48 mm (axis of the knee above the lower end); thigh 25 degrees forward (movement.json)')
    jt('ankle',R.ankle,mir,'estimated','0.738 m from the knee: 48 + 12 cartilage + tibia 690 less 12 (axis lies inside the ankle bone); shank 25 degrees back')
    j[1]['reason']+='; y from the shape of the thigh bone (its lower end lies 109 mm outside the middle of its head when the bone stands upright) and 3 degrees of leaning inward (movement.json)'
    for n,t in R.toes.items():
        nm=dict(I='first toe',II='toe II (inner)',III='toe III (middle)',IV='toe IV (outer)')[n]
        for i,p in enumerate(t):
            last=i==len(t)-1; ti='base of '+nm if i==0 else ('bone tip of the claw of '+nm if last else ('joint between the last bone and the claw of '+nm if i==len(t)-2 else 'joint %d of %s'%(i,nm)))
            why='toe bones of USNM 4734 (Gilmore p. 75; bones 2-4 of toe IV and the claws after Madsen pl. 53) turned into joint spacing with the joint ends of Madsen pl. 54; '+('72 mm above the base of toe II along the middle foot, at its inner rear edge (drawing of MOR 693, both feet); the claw does not reach the ground' if n=='I' else 'directions of the toes from seven tracks (Razzolini et al. 2017): toe II 15 degrees inward, toe IV 21 degrees outward')
            jt(ti,p,mir,'estimated',why)
    jt('shoulder',R.shoulder,mir,'estimated','1.31 m ahead of and 0.28 m below the hip joint: between the volume model of Dempsey et al. 2025 (1.357, 0.298 at this size) and the middle of the socket in the skeleton drawing of MOR 693 (1.29, 0.275); y 0.16-0.22')
    jt('elbow',R.elbow,mir,'chosen','0.272 m from the shoulder: humerus 310 less 20 and 22 mm to the axes, plus cartilage; upper arm 60 degrees behind the vertical, that is 75 degrees from the shoulder blade (bare bones allow 3-81, articulated skeletons show 47-61: movement.json, Senter and Robins 2015); it hangs 15 degrees out so that it lies on the side of the chest')
    jt('wrist',R.wrist,mir,'chosen','0.248 m from the elbow: radius 222 + 22 + 4 mm; elbow angle inside 94 degrees (articulated skeletons 79-106, Senter and Robins 2015)')
    for n,t in R.fingers.items():
        nm=dict(I='finger I (big claw)',II='finger II (longest)',III='finger III (small)')[n]
        for i,p in enumerate(t):
            ti='base of '+nm if i==0 else ('bone tip of the claw of '+nm if i==len(t)-1 else ('joint between the last bone and the claw of '+nm if i==len(t)-2 else 'joint %d of %s'%(i,nm)))
            jt(ti,p,mir,'chosen','lengths from the finger bones of USNM 4734 (Gilmore p. 63) turned into joint spacing with Madsen pl. 44; palm looks inward, fingers half bent: chosen')
    # spine
    centres=[dict(vertebra=v[0],centre=at(v[3]),slope_deg=round(float(v[4]),1),joint_spacing_mm=round(float(v[5]),1)) for v in sorted(R.V,key=lambda v:-v[3][0])]
    d['recommendation']['spine_centres']=dict(points=centres,note='centres of the bodies of all vertebrae, from the head to the tail; slope = front end up; spacing includes 5 mm (neck, back) or 3 mm (tail) of cartilage; hip bones are fused',status='estimated')
    sj=[]
    def s(name,key,reason,status='estimated'): sj.append(dict(name=name,between=key,position=at(J[key]),status=status,reason=reason))
    s('skull on neck','skull|C1','first joint of the neck; nods and turns')
    for k,n in(('C2|C3','neck 5'),('C4|C5','neck 4'),('C6|C7','neck 3'),('C8|C9','neck 2'),('C9|B1','neck 1 (base)')): s(n,k,'neck vertebrae of USNM 4734 (Gilmore p. 43) with the slopes of movement.json')
    for k,n in(('B3|B4','back 3'),('B7|B8','back 2'),('B11|B12','back 1')): s(n,k,'back vertebrae of USNM 4734; little movement here')
    sj.append(dict(name='hips (root)',between='sacrum, stiff from B14|S1 to S5|Ca1',position=[0.0,0.0,round(H,3)],status='estimated',reason='middle between the two hip joints'))
    for k,n in(('S5|Ca1','tail 1'),('Ca3|Ca4','tail 2'),('Ca6|Ca7','tail 3'),('Ca9|Ca10','tail 4'),('Ca13|Ca14','tail 5'),('Ca17|Ca18','tail 6'),('Ca21|Ca22','tail 7'),('Ca25|Ca26','tail 8'),('Ca30|Ca31','tail 9'),('Ca35|Ca36','tail 10'),('Ca41|Ca42','tail 11')): s(n,k,'tail rebuilt from the front tail of USNM 8367 x 0.95, the middle of Madsen\'s composite x 0.97 and the loose rear bones of USNM 4734')
    sj.append(dict(name='tail tip',between='end of the flesh',position=at(R.TIP),status='estimated',reason='48 vertebrae'))
    d['recommendation']['spine_joints']=sj; d['recommendation']['joints']=j
    # stations
    why_trunk=lambda x:('top: spine tips of USNM 4734 (Gilmore total heights) + 15-45 mm; ')+('bottom: belly ribs, coracoid and pubic boot after the skeleton drawing of MOR 693 x 1.038; ' if x>.07 else 'bottom: line from the rear end of the pubic boot to the end of the ischium with skin; ')+('width: ribs hung on their vertebrae (bone 0.25-0.27) + 40 mm' if x>.25 else 'width: hip blades and sockets with muscle, WITHOUT the thighs')
    st=[]
    for x in(1.497,1.42,1.33,1.24,1.12,1.0,.88,.76,.64,.52,.40,.28,.14,0,-.14,-.29,-.40,-.52,-.64,-.80,-.95,-1.10,-1.25,-1.55,-1.90,-2.25,-2.60,-2.95,-3.30,-3.65,-4.0,-4.3,-4.6,-4.8,-4.88,float(R.TIP[0])):
        q=R.station(x); st.append(dict(x=round(x,3),top=round(q['top'],3),bottom=round(q['bottom'],3),half_width=round(q['half_width'],3),widest_at_z=round(q['widest_at_z'],3),centre_of_vertebrae_z=round(q['line_z'],3),status='estimated',reason=why_trunk(x) if x>-.35 else 'top: spines (total heights of Madsen\'s tail x 0.97) + skin; bottom: chevrons (their drop on Madsen\'s plates, Gilmore\'s longest 252 mm) + 10-55 mm muscle and skin; width: side processes + 35-75 mm of muscle in front, 10-25 mm behind Ca13; about a fifth narrower in the first 1.5 m than the volume model of the MOR 693 mount (Bates et al. 2009), about a tenth further back; heavier per metre than that of Dempsey et al. 2025 (76 against 63 kg)'))
    d['recommendation']['body_stations']=st
    d['recommendation']['neck_slices']=dict(note='slices SQUARE TO THE AXIS of the neck; centre is the middle of the vertebra; top and bottom are points in the side view; half width of the flesh',slices=[dict(at=q['at'],centre=at(q['centre']),axis_slope_deg=round(q['axis_slope'],1),above=q['up'],below=q['down'],half_width=q['half_width'],top_point=at(q['top']),bottom_point=at(q['bottom']),widest='about 0.05 m below the centre of the vertebrae',status='estimated',reason='above: spine tips (142-157 mm above the centre) + 20-30 mm; below: side view of MOR 693 x 1.038, throat a little tighter because its jaw is drawn open; width: behind the head the tips of the paroccipital processes, where the neck muscles end (117 mm from the midline, Gilmore p. 25), + 12 mm; further back side processes (half 70-75 mm at C3-C7, 100-120 at C8-C9) + 60-65 mm muscle, no direct evidence: 0.11-0.16 at C4 is defensible') for q in R.neck_sections()])
    ns=R.neck_sections(); s0=R.station(1.497); T=sorted([tuple(q['top']) for q in ns]+[(1.497,s0['top'])]); B_=sorted([tuple(q['bottom']) for q in ns]+[(1.497,s0['bottom'])]); C_=sorted([(q['centre'][0],q['centre'][1],q['half_width']) for q in ns]+[(1.497,s0['line_z'],s0['half_width'])])
    ip=lambda x,L,i=1:float(np.interp(x,[k[0] for k in L],[k[i] for k in L]))
    d['recommendation']['neck_stations_vertical']=dict(note='the same neck as neck_slices, cut by UPRIGHT planes like body_stations; use one or the other. Behind the head (x above 2.15) the slice runs through the rear of the lower jaw: there head.json counts',stations=[dict(x=x,top=round(ip(x,T),3),bottom=round(ip(x,B_),3),half_width=round(ip(x,C_,2),3),widest_at_z=round(ip(x,C_)-.05,3),centre_of_vertebrae_z=round(ip(x,C_),3),status='estimated',reason='interpolated from neck_slices') for x in(2.21,2.14,2.07,2.0,1.92,1.84,1.76,1.68,1.60,1.55)])
    PL=R.placed(); why_={'ilium':('estimated','own LEFT hip blade, Gilmore pl. 10 fig. 2, scale from its length of 672 mm; y: 0.045 at the top edge, 0.145 at the front hook, 0.095-0.135 at the rear end, socket lip 0.182'),
     'pubis':('estimated','own bone as drawn by Marsh (Gilmore Fig. 46, 1/12), turned 6 degrees; y about 0.10 at the socket, 0.02-0.05 from the middle of the shaft down (both sides joined there), boot 0.09 wide to each side in front, a point behind'),
     'ischium':('estimated','own bone as drawn by Marsh, turned with the pubis; y about 0.10 at the socket, 0.03 at the lower end, where both sides touch'),
     'shoulder_blade_and_coracoid':('chosen','own RIGHT bones, Gilmore pl. 5 fig. 2 (mirrored use for the left), scale from the length of 652 mm; slope of 45 degrees chosen; y 0.13-0.23, following the ribs; the coracoid curves inward to y 0.08 in front')}
    d['recommendation']['placed_outlines_side']=dict(note='side view, metres, x forward from the hip joints, z above the ground: bones of USNM 4734 itself at their place in the standing animal',blade_turned_deg=round(PL['_blade_turn_deg'],1),outlines={k:dict(points=[[round(float(a),3),round(float(c),3)] for a,c in PL[k]],status=why_[k][0],reason=why_[k][1]) for k in why_})
    # limbs
    ends=dict(thigh=(R.hip,R.knee),shank=(R.knee,R.ankle),metatarsus=(R.ankle,R.mtp3),upper_arm=(R.shoulder,R.elbow),forearm=(R.elbow,R.wrist))
    why=dict(thigh='fore-aft: from the hip blade (front end +0.30, rear end -0.37 m) and ischium down to the knee; outer: trochanter at y 0.27 + 50 mm; whole volume 0.073 m3 against 0.079-0.089 (Dempsey et al. 2025 at this size) and 0.15 (Bates et al. 2009)',shank='fore-aft: drawing of MOR 693 x 1.038 (317, 283, 228, 170, 135, 131, 139 mm at 0.3-0.9), two thirds of it behind the bone; width 0.72-0.75 of the depth: volume 0.026 m3 against 0.028-0.042 (Dempsey)',metatarsus='fore-aft: drawing x 1.038 (109-144 mm); width: three metatarsals side by side (118 mm at mid-length, 217 at the lower end) + 15 mm skin',upper_arm='humerus (girth about 134 mm) + muscle; volume models give 0.0035-0.005 m3',forearm='drawing of MOR 693 x 1.038: 129, 114, 106 mm fore-aft at 0.1, 0.5, 0.9')
    ls={}
    for n,(a,b) in ends.items():
        ax=(b-a)/np.linalg.norm(b-a); fr=np.array([-ax[2],0,ax[0]]); fr=fr/np.linalg.norm(fr); fr=fr if fr[0]>0 else -fr; out=np.array([0,1.,0]); rows=[]
        for k in sorted(R.LIMB[n]):
            f,re,i,o=R.LIMB[n][k]; c=a+(b-a)*k; rows.append(dict(at=k,centre=r3(c),front=f,rear=re,inner=i,outer=o,front_point=r3(c+fr*f),rear_point=r3(c-fr*re),inner_y=round(float(c[1]-i),3),outer_y=round(float(c[1]+o),3)))
        ls[n]=dict(from_joint=r3(a),to_joint=r3(b),axis=r3(ax),front_direction=r3(fr),slices=rows,status='estimated',reason=why[n])
    ls['note']='left side. at = share of the way from the upper to the lower joint. front, rear, inner, outer = distance of the skin from the straight line between the joints, square to it, in metres. The thigh BONE does not follow that line: the middle of its head lies 109 mm inside the middle of the knee and 122 mm inside the axis of the shaft (Madsen pl. 50 at the size of USNM 4734), so half way down the shaft lies 60-70 mm OUTSIDE the line, and it bows forward 20-30 mm'
    pads=dict(II=[(.060,.050),(.0275,.030),(.0295,.028),(.010,.012)],III=[(.058,.052),(.032,.033),(.0335,.030),(.030,.027),(.011,.013)],IV=[(.055,.046),(.030,.029),(.0315,.027),(.030,.024),(.028,.023),(.009,.011)],I=[(.022,.024),(.018,.020),(.007,.009)])
    ls['toes']=dict(note='flesh at each toe joint: half width, and height of the skin above the joint centre; the sole is the ground (z = 0) under toes II-IV; under the base of toe II and III the sole is lifted 10-25 mm, only the pad under the base of toe IV (125 mm wide) touches',**{n:[dict(joint=i,centre=r3(p),half_width=pads[n][i][0],above=pads[n][i][1]) for i,p in enumerate(t)] for n,t in R.toes.items()},status='estimated',reason='widths of the pads of a track of the same size (surface.json, pads_left_foot_of_this_animal); heights: joint ends of the toe bones + 8 mm')
    fing=dict(I=[(.028,.034),(.022,.026),(.005,.008)],II=[(.029,.031),(.022,.025),(.020,.023),(.005,.008)],III=[(.018,.020),(.014,.016),(.012,.014),(.011,.013),(.003,.005)])
    ls['fingers']=dict(note='flesh at each finger joint: half width across the finger and half height in its bending plane; claw horn see surface.json',**{n:[dict(joint=i,centre=r3(p),half_width=fing[n][i][0],half_height=fing[n][i][1]) for i,p in enumerate(t)] for n,t in R.fingers.items()},palm=dict(breadth=.115,thickness=.055,at='middle of the hand bones'),status='estimated',reason='joint ends of the finger bones (Madsen pl. 44, table of USNM 4734) + 6-8 mm of skin and tendon')
    d['recommendation']['limb_slices']=ls
    # points under the skin
    P=[]
    def b(name,p,status,reason,mid=False): P.append(dict(name=name,position=r3(p),side='middle' if mid else mir,status=status,reason=reason))
    for n in R.SP:
        v=R.CV[n]; a=np.radians(v[4]); b('tip of the spine of '+n,(v[3][0]-np.sin(a)*R.SP[n],0,v[3][1]+np.cos(a)*R.SP[n]),'estimated','total height of the vertebra (Gilmore p. 43; hip: plate 10) less half the height of the body',True)
    for i in sorted(R.TL_BONE_UP): v=R.CV['Ca%d'%i]; b('tip of the spine of Ca%d'%i,(v[3][0],0,v[3][1]+R.TL_BONE_UP[i]),'estimated','Madsen\'s tail x 0.97',True)
    for i,dr in((2,.275),(5,.255),(10,.220),(15,.193),(20,.178),(25,.126),(30,.105),(35,.078),(40,.054)): v=R.CV['Ca%d'%i]; b('lower end of the chevron behind Ca%d'%i,(v[3][0]-.05,0,v[3][1]-dr),'estimated','drop on Madsen\'s plates x 0.97 and half the height of the body',True)
    why_il='sacrum and left hip blade of USNM 4734, Gilmore pl. 10 fig. 2, sacrum level'
    for n,(x,y,z) in R.PT.items(): b(n.replace('_',' '),(x,y,H+z),'estimated',why_il if n.startswith(('ilium','hip')) else ('pubis and ischium of this animal as drawn by Marsh (Gilmore Fig. 46, 1/12: 682 and 573 mm there against 680 and 575 in the table), turned 6 degrees front end down so that the boot lies as in the articulated pelvis of MOR 693 (within 35 mm of it); boot 185 mm wide over both sides' if n.startswith(('pubis','ischium')) else 'femur seen from the front (Madsen pl. 50 x 0.964)'))
    sh=R.shoulder; PL=R.placed(); mk=PL['_blade_marks']; q=PL['shoulder_blade_and_coracoid']; lo=q[q[:,1].argmin()]; h_=lambda v:float(v[1])
    b('upper rear end of the shoulder blade, middle of its edge',(mk[0][0],.185,h_(mk[0])),'chosen','the animal\'s own right blade (Gilmore pl. 5) set at the shoulder joint and sloping 45 degrees up and back (defensible 20-60, see conflicts); its edge is 90 mm wide on the plate and worn, whole about 120 mm: 60 mm to each side')
    b('shoulder blade half way',(mk[1][0],.228,h_(mk[1])),'chosen','same bone, lying on ribs 3-6; blade only 52-60 mm wide here')
    b('front edge of the shoulder girdle (tip of the acromion)',(mk[2][0],.130,h_(mk[2])),'estimated','same bone; the tips of the wishbone lie just in front and inside of it (251 mm apart, own reading of the museum photo)')
    b('front edge of the coracoid',(mk[3][0],.085,h_(mk[3])),'estimated','same bone; the coracoids curve inward to the front of the chest and nearly meet in the middle')
    b('lowest point of the coracoid',(lo[0],.120,h_(lo)),'estimated','same bone, the point behind and below the shoulder joint')
    b('wishbone, tip',(1.400,.125,H-.125),'estimated','at the front of the acromion')
    b('wishbone, middle',(1.443,0,H-.175),'estimated','66 mm from the line between its tips (measured), just ahead of the front edges of the coracoids; about 8 cm under the skin in this outline, 3-4 cm in the drawing of MOR 693, whose neck is raised more',True)
    for n,Q in R.ribs().items():
        i=int(np.argmax(Q[:,1])); b('rib %d, widest place'%n,Q[i],'estimated','ribs of Madsen pl. 39-40 and Gilmore fig. 36 hung on their vertebrae'); b('rib %d, lower end'%n,Q[-1],'estimated','between the drawing of MOR 693 and the lengths of the ribs of Madsen and USNM 8367')
    for x,z in((1.12,-.470),(.95,-.527),(.80,-.560),(.65,-.590),(.50,-.622)): b('belly ribs, middle line',(x,0,H+z),'estimated','lower ends of the belly ribs in the drawing of MOR 693 (restored there) x 1.038; 14 or more rows (Gilmore pl. 15); their side rods rise to the lower ends of the ribs',True)
    b('point of the elbow',R.elbow+R.A(-.038,.005,.012),'estimated','upper end of the ulna, 90 mm deep (Gilmore p. 60)')
    b('front of the knee (crest of the shin bone)',R.knee+R.A(.085,0,-.095),'estimated','crest reaches 85-95 mm in front of the shaft axis, highest 60-120 mm below the joint (Madsen pl. 51)')
    b('front of the thigh bone at the knee',R.knee+R.A(.070,0,.030),'estimated','condyles 182 mm deep; there is no kneecap bone in Allosaurus')
    b('outer side of the knee (head of the fibula)',R.knee+R.A(-.020,.092,-.060),'estimated','fibula upper end 145 mm fore-aft')
    b('heel (rear of the ankle)',R.ankle+R.A(-.060,0,-.030),'estimated','ankle bone 88 mm fore-aft; the middle foot stands on two flat ankle bones 25 mm high')
    d['recommendation']['bony_points']=dict(points=P)
    d['recommendation']['ribs']=dict(note='centre lines of the ribs of the left side, 8 points each, from the upper outer corner to the lower end [x, y, z]; ribs are 40-60 mm wide fore-aft above and 25-30 mm below, 12-20 mm thick',lines={str(n):[r3(p) for p in Q] for n,Q in R.ribs().items()},status='estimated',reason='length and bow from Madsen pl. 39-40 and Gilmore fig. 36; backward slope 15-26 degrees and lower ends from the drawing of MOR 693')
    v,m,tot,vol,com=R.weight()
    d['recommendation']['weight']=dict(value_kg=int(round(tot,-1)),range_kg=[1000,1700],status='estimated',reason='volume of the stations and slices of this table (%.2f m3) with the densities of Snively et al. 2019 (head 990, neck 930, chest and belly 740, the rest 1060 kg/m3) = %d kg'%(vol,round(tot)),parts_kg={k:round(x/(2 if 'each' in k else 1),1) for k,x in m.items()},parts_note='names with "each" = ONE side, in kg and in m3; thigh_each is the part outside the trunk, thigh_each_whole all of it',parts_m3={k:round(x,4) for k,x in v.items()},centre_of_mass_ahead_of_hip_m=round(com,3),centre_of_mass_range_m=[0,.31],centre_of_mass_note='from the parts of this table; Bates et al. 2009 found 0.184 (0.02-0.345) for MOR 693 with a wider chest, a heavier head and neck and a shorter tail, Dempsey et al. 2025 0.28-0.31 for SMA 0005 (movement.json); every 50 kg less in the tail moves it forward by about 0.055 m',other_methods=dict(femur_girth='1036 kg (girth 275 mm estimated from the length; formula error 25 %: 775-1300)',dempsey2025='1153-1282 preferred, 901-1773 extremes at femur 742 mm; x 1.118 = 1290-1433, 1010-1980',bates2009='1501 (1308-1977) for MOR 693; x 1.118 = 1680 (1460-2210)',snively2019='1512 kg for USNM 4734 joined with UUVP 6000',henderson2023='963 for a MOR 693 type; x 1.118 = 1077',allen2013='895-1340; x 1.118 = 1000-1500'))
    d['recommendation']['main_numbers']=dict(femur_mm=770,tibia_mm=690,metatarsal_III_mm=327,hip_height_m=round(H,3),height_of_back_over_the_hips_m=round(R.station(.30)['top'],3),height_of_skull_joint_m=round(float(J['skull|C1'][1]),3),snout_tip=at(R.snout),jaw_joint=at(R.jaw_joint),tail_tip=at(R.TIP),length_horizontal_m=round(float(R.snout[0]-R.TIP[0]),2),length_along_the_spine_m=round(sum(R.lengths.values())+R.SKULL,2),length_reason='skull %.3f m from the neck joint to the snout (head.json: the bones laid together again are 677 mm long, 650-700; Gilmore\'s 640 is a wrong assembly) + neck + back + hip block + tail'%R.SKULL,neck_m=R.lengths['neck'],back_m=R.lengths['back'],hip_block_m=R.lengths['hip_block'],tail_m=round(R.lengths['tail'],3),greatest_body_depth_m=round(max(q['top']-q['bottom'] for q in st),3),greatest_body_width_m=round(2*max(q['half_width'] for q in st),3),width_over_the_thighs_m=round(2*max(R.hip[1]+(R.knee[1]-R.hip[1])*k+R.LIMB['thigh'][k][3] for k in R.LIMB['thigh']),3),angles=dict(R.ANG,source='movement.json, read again before the last build'),status='estimated')
    d['recommendation']['individual']=dict(use='USNM 4734',see='individual.json',age='nearly grown, not a giant: femur 770 mm against 985 mm of the largest common ones (AMNH 290)',sex='unknown')

    d['recommendation']['head_placement']=dict(note='the head is described in head.json in its own frame (mm, x forward along the upper tooth row, y left, z up, 0 = jaw joint). To set it on this body: turn it by the angle below about the y axis, snout down, then put its joint ball on the first neck joint',joint_ball_in_head_frame_mm=[15,0,196],joint_ball_here=at(J['skull|C1']),jaw_joint_here=at(R.jaw_joint),snout_tip_here=at(R.snout),snout_down_deg=R.GUM,range_deg=[0,20],status='estimated',reason='joint ball: head.json, row u_condyle_place (+-15 mm in x, +-10 mm in z); angle: movement.json, alert')
    lo=.075+.365*R.c_(20)+.738*R.c_(30)+.670*R.c_(32); hi=.075+.365*R.c_(8)+.738*R.c_(18)+.670*R.c_(15)
    m=d['recommendation']['main_numbers']; m['hip_height_range_m']=[round(lo,2),round(hi,2)]
    d['recommendation']['where_to_start']=[
     '1. Look at figures/own_recommended_USNM4734_side.png, _top.png and _front.png: they are drawn from the tables of this file alone. All coordinates: metres, x forward from the hip joints, y to the left of the animal, z up from the ground.',
     '2. Skeleton first: spine_centres (%d vertebrae, one point each)'%len(centres)+' and joints (legs, arms, toes, fingers). Then bony_points: these are the places where bone lies under the skin; no skin may lie inside them.',
     '3. Trunk and tail: body_stations, vertical slices at x, from the base of the neck to the tail tip. half_width is WITHOUT thighs and arms; widest_at_z tells where the slice is widest. Super-ellipse with exponent 2.2 to 2.3; over the back narrower toward the spines (ridge about 40-50 mm wide), below the pubic boot a keel.',
     '4. Neck: neck_slices, SQUARE to the axis of the neck, not vertical. They end where the first body station begins (x 1.497). If your tool cuts only upright slices, use neck_stations_vertical instead, never both.',
     '5. Head: head.json, set on the first neck joint as told in head_placement.',
     '6. Limbs: limb_slices, square to the line between the two joints. The thigh overlaps the trunk; its upper third is inside the flesh of the hip.',
     '7. Own bones of this animal already set on the body: placed_outlines_side (hip blade, pubis, ischium, shoulder blade with coracoid; metres). Shapes of single bones: outlines (%d of them, mm); those named CLQ_scaled_to_USNM4734 are other animals brought to the size of this one.'%len(d['outlines']),
     '8. Skin, scales, claws and pads of the feet: surface.json; angles for walking: movement.json.',
     '9. movement.json (02:22) was worked out with the table of 02:20 of this file. Changed since then, as it asked: the front and middle tail is 5-11 percent narrower (tail %d instead of 387 kg, whole animal %d instead of 1320 kg, centre of mass %.2f instead of 0.054 m ahead of the hips), the upper arm is turned back to 75 degrees from the blade, and weights named "each" are now those of ONE side. Unchanged: spine, neck, head, legs, feet, trunk.'%(round(R.weight()[1]['tail']),tot,com)]
    C=[]
    def c(what,chosen,defensible,status): C.append(dict(what=what,chosen=chosen,defensible=defensible,status=status))
    c('length of the thigh bone','770 mm','750 to 795 mm (never the printed 850)','estimated')
    c('standing angles of the leg','thigh 25 forward, shank 25 back, middle foot 13 forward','thigh 15-32, shank 18-30, middle foot 8-20; hip height %.2f to %.2f m'%(lo,hi),'estimated')
    c('height of the head','neck joint %.2f m, snout %.2f m above ground'%(J['skull|C1'][1],R.snout[1]),'neck joint 1.8 to 2.4 m: the neck can bend much more than this','chosen')
    c('slope of the trunk','hips level, back a low arch','whole trunk turned nose up by 0 to 10 degrees about the hip joints (then turn neck, head and tail too)','chosen')
    c('number of tail vertebrae and length of the tail','48, %.2f m'%R.lengths['tail'],'45 to 51; 3.7 to 4.85 m','estimated')
    c('height of the tail tip','%.2f m'%R.TIP[1],'1.2 to 2.1 m','chosen')
    c('width of the chest with flesh','0.62 m','0.54 to 0.76 m','estimated')
    c('width of the neck','half width 0.136 m right behind the head, 0.138 m at C4','behind the head not under 0.12 m, because the bone reaches 0.117 m there; at C4 0.11 to 0.16 m, no direct evidence','chosen')
    c('slope of the shoulder blade','45 degrees to the line of the hips','20 to 60 degrees','chosen')
    c('half distance between the shoulder joints','0.185 m','0.16 to 0.22 m','estimated')
    c('pose of the arm','upper arm 60 degrees back (75 degrees from the blade), elbow bent to 94 degrees inside, palms facing each other, hand hanging down','upper arm 47 to 81 degrees from the blade, elbow 72 to 146 degrees (limits of the bare bones, movement.json); palms never face the ground','chosen')
    c('distance between the feet','0.38 m between the middle toes','0.24 to 0.50 m','estimated')
    c('spread of the toes','toe II 15 degrees inward, toe IV 21 degrees outward','5 to 29 and 14 to 30 degrees (tracks)','estimated')
    c('thickness of thigh and tail base','as in the tables','+15 percent in width still fits the published volume models; -10 percent makes the hip bones show','estimated')
    c('cartilage','36 mm over both ends of the thigh bone, 5 mm per joint of the back, 3 mm per joint of the tail','8 to 49 mm; 3 to 12 mm; 2 to 8 mm','chosen')
    c('weight','%d kg'%d['recommendation']['weight']['value_kg'],'1000 to 1700 kg','estimated')
    d['recommendation']['choices']=C
