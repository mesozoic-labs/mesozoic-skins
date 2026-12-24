"""w6: recommendation (tables), part 1: how to read, looks, suckers, arm, skin relief, chromatophores"""
import sys, json; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from db import *
d=load(); K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; R=d['recommendation']
def v(value,rng,basis,conf,source,note=''):
    assert basis in ('measured','estimated','chosen') and conf in ('high','middle','low')
    r=dict(value=value,range=rng,basis=basis,confidence=conf,source=source)
    if note: r['note']=note
    return r
R['how_to_read']=dict(
 size='all millimetres are for an adult with mantle 110 mm (holotype 112 mm) and arms 190 mm from the mouth to the tip (holotype 151 to 194 mm)',
 axes='x from the mantle toward the arms, y to the animal\'s left, z up. NOTE: the Nanaimoteuthis files use the opposite x (toward the mantle tip).',
 words=dict(back='the upper side of head and mantle',belly='the under side of the mantle',mantle_end='the closed rear end, smallest x',arm_back='the side of an arm away from the suckers',sucker_side='the side of an arm that carries the suckers',D='rim diameter of a sucker',ML='mantle length, mantle end to the line between the eyes',spacing='distance from one crest or grain to the next',height='crest to valley'),
 sucker_z='in the sucker profiles r = distance from the sucker axis, z = 0 at the rim plane and + into the arm, both in units of D',
 rests_on='Everything about skin, colour, web, funnel, lips and pupil is taken from LIVING octopuses. From the fossil come: two rows of round suckers without rings or cirri, their size and spacing, the eye size and place, the ink sac, the muscular body.')
R['looks']=dict(
 A_reef=v('muscular reef octopus: cobbled "patch and groove" skin, low warts, two horns over each eye','-','chosen','low','Octopus bimaculoides and O. vulgaris (allen2014)','right only for the family Octopodidae; cannot be claimed for Keuppia; and such animals smooth their skin when they swim'),
 B_smooth_firm=v('muscular, smooth-skinned octopus: firm body, fine grain below 0.05 mm, wrinkles only where the body folds, dots of colour showing through a clear skin','-','chosen','middle','Callistoctopus xiaohongxu (zheng2022 Fig. 5), Tremoctopus violaceus (jimenez2021), O. cyanea and O. ornatus when swimming (roper_hochberg1988)','RECOMMENDED'),
 C_soft=v('soft, half-jelly open-water or deep-sea octopus','-','chosen','low','-','rejected: muscle is preserved, and all living jelly-bodied octopods live over deep water (kear1995)'),
 why_B='1. Muscle in arms, mantle and suckers is fossilised, so the body was firm. 2. Warts and patches are known in one living octopus family and in cuttlefishes, not in the finned relatives, squids or the open-water octopuses seen here. 3. The animal has fins and is shown swimming, and living octopuses with warts go smooth when they swim. 4. A smooth skin still carries a close picture: colour dots, sucker folds, web strands, wrinkles, eye.')
t=json.load(open(K+'work_surface/suckertable.json')); sh=json.load(open(K+'work_surface/suckershape.json'))
rows=[]
for a,D_,w in zip(t['A'],t['D'],t['W']):
    q=1.2 if a<80 else 1.1; rows.append([a,D_,round(q*D_,2),w])
R['suckers']=dict(
 size_table=dict(columns=['distance from the mouth mm','rim diameter D mm','distance to the next sucker of the same row mm','arm width there mm (fossil, may be flattened)'],rows=rows,basis='estimated',confidence='middle',source='holo_sucker_pitch, fossil_sucker_long, fossil arm widths of the holotype (fossil team)',
   note='largest 3.4 mm (range 3.0 to 4.4) at 50 to 60 mm from the mouth. Check values: holotype sketch at 75 mm 2.4 to 3.6, at 103 mm 1.3 to 2.6; other specimen LI2011 2.2 to 3.7, mean 3.0. Rule for other arms: D = 0.40 x arm width (0.27 to 0.56). The place of the first suckers and the growth from 10 to 40 mm are chosen after living octopuses.'),
 largest_over_ML=v(0.031,[0.027,0.040],'estimated','middle','fossil','living bottom octopuses have larger ones: 0.05 to 0.145 x mantle length. Do not enlarge them: small suckers are a mark of this animal.'),
 count=v('about 200 per arm that are 0.3 mm or wider, plus about 60 buds near the tip',[150,300],'estimated','low','follows from the size table; living octopuses 103 to 302 per arm (amor2014, gonzalez2018, zheng2022)','both rows together'),
 pitch_over_D=v('1.2 up to 80 mm from the mouth, 1.1 beyond',[1.0,1.8],'estimated','middle','1.0 in the holotype sketch (rings touch), 1.8 in LI2011 (arm perhaps stretched)','when an arm is stretched in a pose, stretch this number with it and keep D'),
 rows=v('two rows, middles 1.0 x D apart, each sucker leaning 25 to 40 deg outward from the middle line',[0.55,1.1],'estimated','middle','holo_rows_apart (1.6 to 2.1 mm), fossil_rows_apart, arm_sucker_seat (living)',''),
 step=v(0.33,[0.0,0.5],'estimated','middle','0.31 and 0.34 in the photograph of LI2011; 0.08 to 0.21 in the holotype sketch; 0.5 in most living octopuses','share of the pitch by which one row is shifted against the other: a loose zigzag, readable as leaning pairs. NOT exact pairs.'),
 profile_free=dict(points=sh['free'],basis='chosen',confidence='middle',source='between the relaxed section (tramacere2013 Fig. 2A) and the attached section (Fig. 4C); hole and dish after a living sucker',note='half profile [r, z]; use for suckers that touch nothing; the cup behind the hole is hidden, a dark hole 0.5 x D deep is enough'),
 profile_attached=dict(points=sh['attached'],basis='estimated',confidence='high',source='tramacere2013 Fig. 4C, traced',note='sucker pressed on a wall: rim 1.18 x wider than free, contact ring 0.17 x D wide'),
 stand_above_arm=v('0.55 x D for the large ones, 0.8 x D for those under 1.5 mm',[0.4,1.0],'chosen','middle','Palaeoctopus: some stand as high as they are wide (woodward1896); living O. conispadiceus at least 0.43 x D','rim plane above the skin of the arm'),
 dish=v('pale disc 0.84 x D across, shallow cone 0.30 x D deep',[0.81,0.90],'measured','high','suck_face_dish','depth 0.21 (attached) to 0.47 (relaxed, fixed tissue) x D; chosen in between'),
 hole=v('0.21 x D, round, dark',[0.17,0.35],'measured','high','suck_face_hole, ocon_ratio',''),
 rim=v('soft rounded bead 0.08 x D wide, small groove under it',[0.06,0.13],'measured','high','suck_face_rim, suck_rim_lobe',''),
 rim_folds=v('40 low scallops round the rim, 0.02 x D high; none on suckers under 1.2 mm',[30,60],'estimated','low','60 on a large sucker of O. vulgaris (suck_rim_folds)','a rim that is stretched in contact is smooth'),
 dish_lines=v('20 radial grooves plus fine rings 0.03 x D apart, 0.01 x D deep (0.03 mm on the largest)',[18,40],'estimated','middle','suck_radial_lines, suck_ring_grooves, suck_groove_depth','use only as fine bump; at 3 mm it is hardly seen'),
 stalk=v('waist 0.80 x D wide, 0.3 x D behind the rim, 2 to 3 soft ring folds 0.12 x D apart and 0.03 x D high; skin of the arm runs up onto it',[0.75,0.85],'estimated','middle','suckA_waist; kier_smith1990 (short muscular base under the arm skin, can double its length)',''),
 none_of=v('no horny ring, no teeth, no pegs, no cirri, no enlarged male suckers','-','estimated','high','fuchs2020 diagnosis; rings and teeth belong to squids and cuttlefishes','the microscopic hairs in the cup (0.05 mm long) are invisible'),
 first_ones=v('first pair 10 mm from the mouth, D 1.6 mm, one behind the other rather than side by side',[6,14],'chosen','low','living octopus from below (zheng2022 Fig. 2C)',''),
 tip=v('last 2 mm: buds 0.05 to 0.15 mm in one line that opens into two rows; tip rounded, 0.043 mm wide at the end, 0.24 mm wide 0.33 mm from the end',[0.04,0.15],'measured','middle','arm_tip (O. vulgaris), kim2026','keep a tip radius of at least 0.15 mm in the mesh; paint the rest'))
R['arm']=dict(
 section=v('nearly round: muscle core as high as wide; the sucker side flattened over the middle 0.8 of the width',[0.95,1.15],'measured','middle','arm_core (3.15 x 3.14 mm), outline arm_section_bimaculoides_*','height / width without suckers; two outlines are stored'),
 skin_sleeve=v('back 0.044, sides 0.060, sucker side 0.074 x core width: 0.35 to 0.6 mm on a 9 mm arm',[0.04,0.08],'estimated','middle','arm_skin_thick',''),
 nerve=v('hollow 0.42 x core width in the middle, not visible outside',[0.38,0.45],'measured','middle','arm_nerve_cavity','matters only for a see-through tip: a slightly whiter line in the middle'),
 middle_strip=v('no raised keel: a shallow zigzag valley 0.3 to 0.5 mm deep between the two rows, crossed by thin skin folds that run from stalk to stalk',[0.2,0.8],'chosen','low','arm section of O. bimaculoides','the "crest between the rows" of some drawings is only the folded skin of a shortened arm'),
 web_crest=v('from the web edge outward a skin crest along both sides of the arm, 0.8 mm high at the web, 0 at half the arm',[0.3,1.5],'chosen','low','web_edge_* outlines (the web leaves the arm side at 1.25 to 1.35 x its middle depth)',''),
 bend_wrinkles=v('on the inner side of a bend ring wrinkles 1.2 mm apart, 0.12 mm high (0.8 / 0.08 beyond half the arm); none on the outer side',[0.5,2.0],'chosen','low','living octopuses (skin at rest and in motion, Nanaimoteuthis pack)','bend them with the pose'))
def reg(where,B,shape,A,reason,basis='chosen'):
    return dict(where=where,recommended_spacing_height_mm=B,shape=shape,reef_look_spacing_height_mm=A,basis=basis,reason=reason)
R['skin_relief']=dict(
 about='two numbers per layer: spacing mm, height mm (crest to valley). The first pair is the grain, a second pair a wider, softer wave. Everything chosen after living octopuses. Anchors: smallest real grain 0.048 high x 0.16 mm wide (O. vulgaris); patches 5.0 mm apart with grooves 1.1 mm wide at this size (O. bimaculoides); warts on the arm 0.33 high x 1.4 mm wide.',
 regions=dict(
  mantle_end=reg('x/ML 0 to 0.08',[[1.5,0.08]],'rings round the end, soft',[[3.0,0.30]],'skin is gathered where the bag closes'),
  mantle_back=reg('x/ML 0.08 to 0.75, upper third of the girth',[[0.5,0.04],[4.0,0.10]],'round grain; the wave runs across the body, stronger when the mantle is squeezed',[[5.0,0.50],[0.65,0.10]],'smooth species "no papillae or patch"; grain at the lower end of what is measured'),
  mantle_side=reg('x/ML 0.08 to 0.85, middle third of the girth',[[0.5,0.03],[4.0,0.08]],'as the back, fading downward',[[4.5,0.35],[0.6,0.08]],'relief weaker toward the belly in all living species seen'),
  mantle_belly=reg('x/ML 0.05 to 0.85, lower third',[[0.4,0.02]],'nearly glass-smooth, taut',[[0.6,0.05]],'underside smooth even in warty species'),
  mantle_opening_lip=reg('front edge of the mantle, sides and below',[[0.8,0.05]],'rounded lip 1.0 mm thick, fine lengthwise pleats when closed',[[0.8,0.08]],'measured lip about 1 mm (Callistoctopus)'),
  nape=reg('x/ML 0.75 to 0.92 on the back',[[1.5,0.12]],'2 to 5 cross wrinkles, no collar edge: head and mantle are one on the back',[[2.0,0.25]],'fusion of head and mantle is seen in the fossils'),
  head_top=reg('between the eyes',[[0.5,0.04],[2.5,0.10]],'grain plus soft cross folds',[[3.0,0.30]],'as the back'),
  eye_bulge=reg('dome over each eyeball',[[1.2,0.08]],'rings round the opening, widening outward',[[1.5,0.20]],'skin slides over the ball'),
  eye_ring=reg('0 to 1.5 mm round the opening',[[0.4,0.06]],'fine pleats pointing to the pupil; lid edge 0.3 mm thick',[[0.5,0.10]],'ring-shaped muscular fold (hanke2019)'),
  horns_over_eye=reg('above each eye',[],'NONE',[[4.0,3.0]],'only in Octopodidae; two or three small ones 2 to 8 mm long in the reef look'),
  cheek=reg('below and behind the eye down to the funnel',[[1.0,0.06]],'soft lengthwise folds',[[1.5,0.12]],'folds when the mantle closes'),
  head_belly=reg('under side of the head beside the funnel',[[0.6,0.03]],'smooth',[[0.6,0.05]],'underside'),
  funnel=reg('free tube',[[0.6,0.02]],'smooth, faint lengthwise lines; three or four rings when bent',[[0.6,0.05]],'living O. bimaculoides Fig. 9A: smooth tube'),
  funnel_rim=reg('last 2 mm of the tube',[[0.5,0.04]],'rounded lip 0.8 to 1.0 mm thick',[[0.5,0.05]],'read off the same picture'),
  arm_bases=reg('back of the arm crown to 30 mm from the mouth',[[0.5,0.03],[2.0,0.10]],'folds along the arms and in the hollows between them',[[3.0,0.25]],'skin gathers when the arms are together'),
  arm_back_near=reg('30 to 100 mm from the mouth',[[0.4,0.03]],'grain; ring wrinkles only on the inner side of bends',[[2.0,0.30]],'grain shrinks with the arm'),
  arm_back_far=reg('100 to 165 mm',[[0.3,0.02]],'grain',[[1.0,0.10]],'as above'),
  arm_side=reg('beside the sucker rows',[[0.4,0.03]],'grain; pleats up to each stalk',[[1.0,0.10]],'as above'),
  arm_tip=reg('last 25 mm',[[0.15,0.01]],'smooth, wet, see-through',[[0.2,0.02]],'closed colour organs 0.012 to 0.020 mm are the only texture there'),
  between_sucker_rows=reg('sucker side, middle strip',[[0.5,0.10]],'thin folds from stalk to stalk',[[0.5,0.15]],'loose skin over the moving stalks'),
  sucker_stalk=reg('ring wall below each rim',[[0.4,0.10]],'2 to 3 rings on the largest; scale with D (0.12 D, 0.03 D)',[[0.4,0.10]],'kier_smith1990'),
  web_outside=reg('skin between the arms, upper side',[[1.5,0.05]],'forked muscle strands fanning from the arm bases',[[3.0,0.15]],'net of strands photographed in a living smooth octopus'),
  web_inside=reg('under side of the web',[[1.0,0.08]],'pleats radiating from the mouth, white strands 0.2 to 0.4 mm wide',[[1.0,0.10]],'same picture'),
  web_edge=reg('last 0.5 mm of the web',[[0.0,0.0]],'rounded border 0.5 mm thick, a little thicker than the web beside it; hollow curve between the arms',[[0.0,0.0]],'measured border in Callistoctopus'),
  fin_upper=reg('upper face of the fin',[[0.6,0.02]],'faint rays from the root to the edge',[[0.6,0.02]],'no warts on any living fin seen'),
  fin_lower=reg('under face of the fin',[[0.6,0.015]],'as above, flatter',[[0.6,0.015]],'as above'),
  fin_root=reg('3 mm wide ring where the fin joins the mantle',[[1.0,0.10]],'2 to 4 folds along the root line',[[1.0,0.15]],'folds when the fin beats'),
  fin_edge=reg('outer 1 mm of the fin',[[0.0,0.05]],'one shallow crease 0.45 mm inside the edge; edge radius 0.25 mm',[[0.0,0.05]],'measured on a bobtail squid'),
  mouth_field=reg('within 8 mm of the mouth',[[0.6,0.08]],'pleats toward the mouth',[[0.6,0.10]],'closed mouth photographed in Callistoctopus'),
  lips=reg('ring round the beak, 5 mm across',[[0.3,0.10]],'two soft rings, the inner one finely fringed',[[0.3,0.12]],'chosen; no lip data at this size were found')))
def ch(where,all_,vis,state,note): return dict(where=where,all_per_mm2=all_,dark_ones_seen_in_a_photo_per_mm2=vis,open_share=state,basis='chosen',reason=note)
R['chromatophores']=dict(
 sizes=v({'closed':[0.02,0.04],'open, yellow and orange':[0.06,0.12],'open, red-brown':[0.10,0.20],'open, dark brown':[0.15,0.30]},'mm','estimated','middle','up to 0.30 mm open and 230 per mm2 in a grown octopus (hadjisolomou2021, second-hand); 0.10 mm dots 0.16 mm apart on O. conispadiceus (ocon_rimdots)','they do NOT shrink or grow with the body: the same dots on a small and a large octopus. That makes 31 cm look like 31 cm.'),
 layers='yellow and orange dots lie on top, red-brown and brown below; under them a thin whitish-silver reflecting layer; all within the outer 0.06 mm of the skin (depths read off allen2014 Fig. 2E, F)',
 regions=dict(
  mantle_back=ch('back',230,40,0.6,'density of the published count; dots merge into even colour at arm\'s length'),
  mantle_side=ch('side',200,30,0.4,'less and less open downward'),
  mantle_belly=ch('belly',80,6,0.1,'open-water octopuses are pale below'),
  mantle_end=ch('mantle end',230,45,0.7,'usually the darkest part'),
  head_top=ch('head',230,45,0.65,'as the back'),
  eye_ring=ch('ring round the eye',300,60,0.7,'eye bar and ring are the most common marks of living octopuses'),
  arm_back_near=ch('arm back, near half',230,40,0.6,'as the back'),
  arm_back_far=ch('arm back, far half',500,60,0.5,'rises toward the tip'),
  arm_tip=ch('last 10 mm of the arm',1400,120,0.3,'1400 to 1750 per mm2 measured at the tip of O. vulgaris'),
  arm_side_line=ch('one or two rows of dark dots along each arm side beside the suckers',0,2,1.0,'measured in Callistoctopus ("one or two lines"); dots 0.3 mm, 1 to 2 mm apart; an optional detail'),
  between_sucker_rows=ch('sucker side',30,4,0.1,'pale'),
  sucker_rim=ch('outer edge of the rim',60,38,0.5,'38 per mm2 seen on O. conispadiceus, none on the dish'),
  sucker_dish=ch('dish',0,0,0,'never pigmented'),
  web_outside=ch('web, upper side',120,15,0.4,'thinner toward the edge, 5 dark ones per mm2 in the outer half'),
  web_inside=ch('web, under side',30,4,0.15,'dots of the other side shine through'),
  fin_upper=ch('fin, upper side',120,20,0.4,'dots only on the inner 0.4 of the width, then none (bobtail squid)'),
  fin_lower=ch('fin, under side',0,0,0,'none (bobtail squid)'),
  funnel=ch('funnel',40,5,0.2,'few dots in O. bimaculoides')))
save(d); print({k:len(x) for k,x in d.items()}, len(R['skin_relief']['regions']), len(R['chromatophores']['regions']))
