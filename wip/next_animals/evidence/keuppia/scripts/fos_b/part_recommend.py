"""Recommended reconstruction and the comparison with the main project model."""
import json,math
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
g=json.load(open(K+'work_fossils/geo.json')); G=g['G']; h=json.load(open(K+'work_fossils/geo2.json')); H=h['H']; T=json.load(open(K+'work_fossils/holo/arm_table.json'))
def v(value,unit,status,reason,**k): return dict(value=value,unit=unit,status=status,reason=reason,**k)
mir=lambda p:[[a,-b]+([c] if False else []) for a,b in p]
arm_w=G['arm_width']
flat=dict(zip(G['arm_flat_median']['distance'],G['arm_flat_median']['median']))
R=dict(
 summary='A small, firm, smooth-swimming muscular octopus, 316 mm long with straight arms, 50 mm wide, about 170 g. Body as in an ordinary living octopus but with thinner, shorter arms and small suckers; two shell blades hidden under the skin of the rear back; small paired fins beside them as a removable, inferred part.',
 frame='mm; origin = mouth, x toward the arms, y to the animal\'s left, z to the back. Body and arm crown lie on one straight line in the neutral pose (z = 0 through the centre of every section)',
 lengths=dict(
  mantle_length=v(112,'mm','measured','rear end to the middle between the eyes, holotype photograph (112.3) and published value'),
  rear_end_to_mouth=v(128,'mm','measured','holotype photograph; the eyes stand 15.6 mm behind the mouth'),
  whole_animal=v(316,'mm','estimated','128 + 188 mm, arms straight')),
 living_cross_section=dict(
  why='The slab shows a film 62.6 mm wide. A closed tube pressed flat has half its girth as width, so the living girth lies between 125 mm (pressed quite flat, no stretching) and about 180 mm (the outline simply is the living width)',
  cases=G['cases'],used='b_sagged',
  how_b='the bag had sagged to a height of 0.4 x its width when the mud closed over it (chosen); same girth 144 mm, brought back to height 0.85 x width gives 49.5 x 42.0 mm',
  check='volume tip to x -8: 132 cm3. A body as in case a would hold 212 cm3 and look like a ball; living octopuses of this mantle length have a mantle width of 0.46 to 0.90 x mantle length measured on limp, spread animals',
  status='chosen'),
 mantle=dict(
  width=v(50,'mm','estimated','case b above; 0.45 x mantle length',range=[43,63]),
  height=v(42,'mm','chosen','0.84 x width; the only measured height that was found is 0.87 x width in a living finned octopus (Cirrothauma magna, Nanaimoteuthis pack)',range=[36,53]),
  widest_at=v(-88,'mm (x)','measured','40 mm from the rear end on the photograph'),
  rear_end='broad and round, not pointed: 14.8 mm half width already 6 mm from the tip',
  wall_thickness=v(3,'mm','chosen','not preserved and no source opened; it shows only at the lip of the mantle opening (rounded edge 1 mm thick, surface.json)',range=[2,4]),
  opening=v(dict(front_edge_below_x=-36,front_edge_at_the_sides_x=-32,upper_ends_z=0,length_along_the_curve=54),'mm','chosen','below and at the sides only; the back is grown together with the head. 54 mm = half of the girth there. Living: 0.36 to 0.50 of the girth in Bathypolypus bairdii; 0.53 to 0.66 x mantle length (59 to 74 mm at this size) in Callistoctopus and Tremoctopus (surface.json)',range=[40,73])),
 body_stations=dict(columns=['x','distance from the rear end','half width','half height'],rows=G['stations'],unit='mm',status='estimated',reason='measured flattened half widths (left and right averaged) x 0.79 on the mantle and x 0.84 on the head, half height 0.84 of the half width, rising to a round section at the mouth; ellipses centred on z = 0',volume_cm3=G['body_volume_cm3'],mantle_part_cm3=G['mantle_volume_cm3']),
 head=dict(
  width_between_the_eye_bulges=v(36.4,'mm','estimated','flattened 43.3 mm x 0.84'),
  width_over_the_eye_bulges=v(42,'mm','estimated','two 15 mm eyeballs with centres 26 mm apart plus 0.5 mm skin on each side; must stay below the flattened 43.3 mm',range=[40,43.3]),
  height=v(31,'mm','estimated','0.86 x width'),
  neck='none: the narrowest place (43.3 mm flattened, 35.4 living, x -24 to -20) is 0.70 of the widest. No fold, no collar on the back'),
 eyes=dict(
  diameter=v(15,'mm','estimated','long axes of the pressed capsules 14.2 (left) and 15.6 mm (right)',range=[14,15.6]),
  centre=v([[-15.6,13,8],[-15.6,-13,8]],'mm','estimated','x from the photograph (left -14.7, right -16.5); y between the pressed centres (15.0 and 13.0) and what fits into the head; height above the axis chosen: high on the sides, as in living octopuses',range='y 12 to 14, z 5 to 9'),
  look='sideways; opening, pupil and lids in surface.json'),
 mouth=dict(
  place=v([0,0,0],'mm','measured','front of the buccal mass, centre of the arm crown'),
  buccal_mass=v([15.9,11.2],'mm (length x width)','measured','holotype; hidden inside, x -15.9 to 0'),
  beak=v(dict(upper_beak_length=14,hood=6,centre_x=-7),'mm','estimated','no beak was reported. 0.142 to 0.155 x mantle length in Octopus insularis gives 16 to 17 mm, but the buccal mass of the holotype is only 15.9 mm long, so 14 (12 to 15)',range=[12,15])),
 funnel=dict(
  centreline=v([[-52,0,-11],[-43,0,-13],[-34,0,-15.5],[-24,0,-18],[-14.5,0,-20]],'mm','chosen','below the head on the middle line; the first two points lie inside the mantle'),
  width_at_these_points=v([19,17,15,12,9],'mm','estimated','0.13 x mantle length at the root and 0.09 at the tip (O. bimaculoides), 0.185 inside'),
  free_length=v(20,'mm','estimated','0.12 to 0.31 x mantle length in living species',range=[13,34]),
  total_length=v(39,'mm','estimated','0.35 x mantle length; living octopuses of this size 0.19 to 0.69',range=[28,60]),
  wall=v(0.9,'mm','chosen','surface.json')),
 arms=dict(
  length_each=dict(unit='mm from the mouth',status='estimated',reason='188 = mean of the four arms that can be followed to a tip; the arms of the right side run out earlier and are mirrored; the last 3 to 63 mm of the traced arms are dotted (inferred) in the authors\' drawing. Published: about 202 mm "of equal length", counted from about the eyes',range=[180,203],
   recommended=dict(I_left=188,I_right=188,II_left=188,II_right=188,III_left=188,III_right=188,IV_left=188,IV_right=188),
   on_the_fossil=dict(I_left=193.8,I_right='at least 109.6',II_left=186.8,II_right='at least 150.7',III_left=180.4,III_right='158.9 (tip curled)',IV_left=188.3,IV_right='168.0 (tip curled)')),
  sucker_side='faces the middle axis of the arm cone; the back of the arm faces outward and runs on into the skin of the head',
  individual_variation='make them differ by up to +-4 % (e.g. I 194, II 187, III 182, IV 188) so that they do not look copied',
  stations=dict(columns=['share of the arm','mm from the mouth','width','height without suckers'],rows=arm_w,unit='mm',status='estimated',reason='width: median of the flattened widths of all arms x 1.0 (a solid muscle rod hardly spreads; the bases are rounded up toward the published 10 mm); height 0.95 x width, living arms are round (3.15 x 3.14 mm core in surface.json)'),
  shape='thick and almost even for the first quarter, then a fast fall to half the width at half the length, then a long thin tip. NOT a straight cone',
  one_arm_volume=v(G['one_arm_volume_cm3'],'cm3','estimated','from the table'),
  base_ring=v(dict(radius_of_the_middle_lines=11.5,angles_from_the_back_midline_deg=dict(I=22.5,II=67.5,III=112.5,IV=157.5),x=0),'mm, deg','chosen','eight arms of 9.4 mm side by side need a ring of 12 mm radius; at 11.5 mm they touch and melt together, as in every octopus',outer_diameter=32),
  order_on_the_slab='from the animal\'s left: III left, II left, IV left, IV right, I left, I right, II right, III right (the two ventral arms were pressed up between the dorsal ones)'),
 web=dict(
  depth_from_the_mouth=v(dict(A=26,B=28,C=28,D=26,E=20),'mm to the middle of the edge','chosen','not preserved. 0.15 x arm length as in Palaeoctopus (15 mm on arms of about 100 mm). Between the arms of the holotype there is bare rock from 24 to 43 mm outward; a thin web may have rotted there',range=[15,40]),
  thickness=v(dict(at_the_arms=1.0,middle=0.6,near_the_edge=0.35),'mm','chosen','no measured web was found; surface.json proposes the same order')),
 suckers=dict(
  rows=v(2,'rows, loose zigzag: one row shifted by a third to a half of the spacing','measured','photograph of LI2011; Treatise 138'),
  count_per_arm=v(236,'2 x 118','estimated','spacing law of the holotype carried to the tip; the last 40 per row are smaller than 1 mm',range=[160,300]),
  table=dict(columns=['share of the arm','mm from the mouth','arm width','sucker diameter','spacing inside one row','distance of each row from the middle line','suckers of the row up to here'],rows=G['sucker_table'],unit='mm',status='estimated',reason='47 to 103 mm: measured spacing on the holotype drawing (4.1 mm at 50, 2.5 at 70, 1.85 at 90, 1.7 at 100); nearer the mouth: published 5 mm at the arm base; farther out: same share of the arm width. Diameter 0.78 to 0.89 of the spacing'),
  first_sucker=v(8,'mm from the mouth','chosen','not visible on the fossil'),
  positions_of_one_row=G['sucker_positions_row1'],diameters_of_one_row=G['sucker_diameters_row1'],
  shape='round, no horny ring, no fringe (cirri); short stalk; see surface.json for the section'),
 shell_inside=dict(
  blades=v(dict(length=[18.8,19.3],width=[10.5,9.5],gap_at_the_rear_tips=5.0,span=36.9,x=[-125.8,-110.8]),'mm (left, right)','measured','holotype close-up; outlines holotype_blade_left/right (flattened)'),
  thickness=v(0.4,'mm','chosen','"flat, laminated"; no thickness was given in the works that I opened',range=[0.2,0.8]),
  place=v(dict(under_the_skin_of_the_back=True,inner_edge=[-122,3.0,12.1],crust_centre=[-116.5,13.7,10.3],crust_outer_edge=[-115,16.1,8.5]),'mm [x,y,z], left side','estimated','flattened distances from the middle line laid along the curve of the living mantle'),
  effect_outside='none, except a slightly flatter, smoother back over the last 18 mm'),
 fins=dict(
  decision=v('small paired fins as a separate, switchable part','','chosen','no outline is preserved in any Keuppia. For: crusts read as fin cartilage in both species, family diagnosis with fins (2020), fins in Palaeoctopus. Against: lead author in 2009 "they didn\'t have these structures", same crusts in the finless Styletoctopus. See statements "fins: ..."'),
  probability='about 6 to 4 for fins (own judgement)',
  root=v([H['fin_recommended']['root_front'],H['fin_recommended']['root_rear']],'mm [x,y,z], left side, front and rear end; mirror y for the right','estimated','the root covers the crust and reaches 9 mm further forward, as the root does in Palaeoctopus (0.29 to 0.33 of the body breadth)'),
  root_length=v(H['fin_recommended']['root_length'],'mm','estimated','both fins of Palaeoctopus 14.2 and 12.6 mm x 1.5'),
  length=v(H['fin_recommended']['length_mid_root_to_tip'],'mm, middle of the root to the tip','estimated','both fins of Palaeoctopus 12.1 and 15.2 mm x 1.46 (by body breadth); by length 28, by body size 22',range=[15,28]),
  breadth_along_x=v(H['fin_recommended']['width_along_x_at_share_of_length'],'mm at 25, 50, 75, 90 % of the length','estimated','mean outline of both fins'),
  span=v(H['fin_recommended']['span_over_both'],'mm over both fins','estimated','Palaeoctopus: 1.60 x body breadth (64 on 40 mm); here 1.46 x the living, 1.16 x the flattened width'),
  area=v(H['fin_recommended']['area_mm2'],'mm2 each','estimated','from the outline'),
  thickness=v({'root':3.0,'half way':1.8,'0.9 of the length':0.7,'rim':0.4},'mm','estimated','0.15 x fin length at the root in Stauroteuthis (surface.json)'),
  outline='outlines.recommended_fin_left_top_view: a rounded triangle, front edge almost straight, tip blunt and a little in front of the middle of the root',
  height_on_the_side='root at 28 deg above the horizontal: z +8.9 in front, +5.6 behind',
  held='flat out to the sides, slightly raised (10 deg); in a jet folded back along the body',
  without_fins='If the part is left out, the skin runs smooth over the rear sides; nothing else changes'),
 inside_for_an_xray_picture=dict(
  ink_sac=v(dict(x=[-78.0,-63.7],y=[-3.9,3.7],duct_to_x=-57.9),'mm','measured','holotype; in life in the lower half of the body (z about -8, chosen)'),
  gills=v(dict(left=dict(x=[-79.0,-61.5],y=[24.3,30.8]),right=dict(x=[-82.7,-72.8],y=[-25.2,-19.7])),'mm, flattened','measured','holotype; in life against the side walls at y about +-19'),
  muscles='two lengthwise muscle strips beside the ink sac, x -77 to -58, y about +-11 (labelled "longitudinal muscle (adductor?)")'),
 weight=v(173,'g','estimated','(141.5 body - 24 water in the mantle + 44 arms + 3 fins and web) cm3 x 1.05; the amount of water is chosen. Low end: Callistoctopus xiaohongxu, 39.2 g at mantle 83.3 mm, scaled by the cube of the length = 95 g; high end: body as wide as the flattened fossil',range=[95,245],mantle_full_of_water=198),
 neutral_pose=dict(
  about='arms spread evenly in a slender cone, straight body; 11 points per arm, equal steps along the arm (18.8 mm)',centrelines=H['pose'],angle_to_the_body_axis_deg=[[0,24],[20,24],[60,16],[120,12],[188,17]],reach_x=H['pose_reach_x'],radius_of_the_tips=H['pose_tip_radius'],unit='mm',status='chosen',reason='keeps all arms clear of each other for skinning; the swimming and resting poses belong to the movement part'),
 which_living_group=[
  dict(feature='firmness, mantle bag, no neck fold',like='muscular octopuses (Octopus, Callistoctopus)',why='mantle muscle fossilised; outline smooth; head grown to the mantle',alternative='jelly-bodied finned octopuses: rejected, their bodies are soft and wide (width 0.82 x mantle length, web to 1.6 x)'),
  dict(feature='mantle shape',like='Callistoctopus xiaohongxu (female with mantle 83 mm: width 0.46 x mantle length), slimmer than Octopus vulgaris',why='flattened width 0.56 x mantle length, so the living width was less; living Octopus 0.58 to 0.73, Ocythoe 0.84 to 0.90',alternative='0.38 to 0.56'),
  dict(feature='arms',like='Octopus in form, but short and slender for the body; nearest in length Benthoctopus robustus (1.6 x mantle length)',why='arms 1.7 x mantle length from the mouth, base 0.084 x mantle length; Octopus tetricus group 3.4 to 4.2 and 0.18 to 0.21, Callistoctopus 1.6 to 3.4 and 0.087 to 0.18. For their own length they are as thick as living ones: 0.050 x length against 0.047 to 0.063',alternative='-'),
  dict(feature='suckers',like='two rows as in Octopus, but small',why='0.044 x mantle length at most; living bottom octopuses 0.05 to 0.145, open-water Ocythoe and Tremoctopus 0.05. Against the arm width 0.54 at the base and 0.36 at 48 mm; living 0.40 to 0.67',alternative='-'),
  dict(feature='web',like='shallow, as in Callistoctopus (0.16 to 0.23 x arm) or Palaeoctopus (0.15)',why='bare rock between the arms from 24 to 43 mm outward; no web preserved',alternative='deep web of finned octopuses: rejected'),
  dict(feature='eyes',like='ordinary Octopus',why='capsules 0.13 to 0.14 x mantle length; open-water Ocythoe 0.24 to 0.34 and finned octopuses 0.31 have much larger eyes',alternative='-'),
  dict(feature='funnel',like='Octopus',why='not preserved',alternative='larger as in Ocythoe (0.52 to 0.61 x mantle length) if it lived in open water'),
  dict(feature='fins',like='Palaeoctopus, not living finned octopuses (fin 0.81 x mantle length there, 0.18 here)',why='nearest relative with fins preserved',alternative='none at all'),
  dict(feature='way of life',like='swimmer over the bottom of a shelf sea',why='thin arms, small suckers, smooth body; the authors wrote "pelagic or bentho-pelagic" (second-hand)',alternative='ordinary bottom octopus')],
)
C=[]
def c(q,model,ev,unit,status,note=''):
    d=dict(quantity=q,model=model,evidence=ev,unit=unit,status_of_evidence=status)
    if isinstance(model,(int,float)) and isinstance(ev,(int,float)): d['difference']=round(model-ev,2); d['difference_percent']=round(100*(model-ev)/ev,0) if ev else None
    if note: d['note']=note
    C.append(d)
c('rear end of the mantle to the middle between the eyes',97.5,112.3,'mm','measured','the model uses 112 mm for the mantle body itself and lets the eyes sit inside its front: 15 mm too short')
c('rear end to the mouth / arm bases',114,128,'mm','measured','move the rear end back by 14 mm, keep the eyes at x = -16')
c('whole length with straight arms',316,316,'mm','estimated','equal by chance: body 14 mm too short, arms 14 mm too long')
c('greatest width of the mantle',63,50,'mm','estimated','63 is the width of the fossil after it was squashed')
c('greatest height of the mantle',48,42,'mm','chosen')
c('girth at the widest place',178.1,143.9,'mm','estimated','a tube 62.6 mm wide when pressed flat has a girth of 125 mm; the model has 1.42 times that')
c('place of the greatest width, from the rear end',47,40,'mm','measured')
c('volume of head and mantle',183.8,141.5,'cm3','estimated')
c('width 15 mm in front of the rear end',50.6,39.6,'mm','estimated')
c('width at the neck (x -24)',42.8,35.4,'mm','estimated','flattened 43.8')
c('narrowest / widest width',0.68,0.70,'share','measured','same shape: no neck. Right in the model')
c('head width at the eyes, without the eye bulges',43.4,36.4,'mm','estimated','flattened 43.3')
c('head height at the eyes',30.8,31.4,'mm','estimated')
c('distance between the eye centres',35.6,26,'mm','estimated','flattened 28.0')
c('height of the eye centre above the mouth',17.6,8,'mm','chosen','the model body lies 19 mm higher than its arm crown')
c('x of the eyes',-16.5,-15.6,'mm','measured','right in the model')
c('eye',[10,5.4],15,'mm','estimated','model: visible iris 10 x 5.4 mm; evidence: whole eyeball; its opening is about 10.5 x 8 mm (surface.json)')
c('body axis above the arm crown',19,0,'mm','chosen','in the model the arms leave the underside; an octopus carries them round the mouth in line with the body')
c('arm length from the mouth',202,188,'mm','measured','202 mm is counted from the eyes')
c('longest minus shortest arm',0,13.4,'mm','measured','I left 193.8, III left 180.4')
c('arm width at the base',10.0,9.4,'mm','estimated')
c('arm width at 50 mm',7.8,8.4,'mm','measured')
c('arm width at 100 mm',5.5,4.8,'mm','measured')
c('arm width at 150 mm',3.3,3.3,'mm','measured')
c('arm width at 180 mm',2.0,1.6,'mm','measured','model: straight cone 10 to 1 mm; fossil: even, then falling fast, then a long thin tip')
c('volume of the eight arms',47,44,'cm3','estimated')
c('arrangement of the arm bases','flat half ring 26 x 36 mm, all at one height','full ring, middle lines on a radius of 11.5 mm round the mouth','mm','chosen')
c('sucker rows','2, side by side in exact pairs','2, zigzag','','measured','LI2011')
c('largest sucker',4.9,4.94,'mm','estimated','published 5 mm')
c('sucker diameter at 48 mm',3.9,3.05,'mm','measured','2.8 across, 3.3 along the arm')
c('spacing inside a row at 50 mm',6.4,4.1,'mm','measured')
c('spacing inside a row at 90 mm',5.1,1.85,'mm','measured')
c('suckers in one row',51,118,'count','estimated','24 are drawn between 47 and 103 mm alone; the model has 10 there')
c('first sucker from the mouth',6,8,'mm','chosen')
c('web','none','20 to 28 mm deep','mm','chosen')
c('fins','none','20 mm long, root 21 mm, 6 to 26 mm from the rear end; or none','mm','chosen','see fins; the model is not wrong here, but should say that it leaves them out')
c('shell blades','none','two, 19 x 10 mm, 2 to 17 mm from the rear end','mm','measured','not visible outside')
c('ink sac','none','14.3 x 7.6 mm, 50 to 64 mm from the rear end','mm','measured','not visible outside')
c('buccal mass','none','15.9 x 11.2 mm','mm','measured')
c('funnel','24 mm, on the animal\'s right (y -4 to -26 mm), 15 to 6 mm wide','39 mm, 20 of it free, on the middle line, 15 to 9 mm wide','mm','estimated','a living octopus can turn it to either side; rest place is the middle')
c('mass',238.6,173,'g','estimated','range 95 to 245')
c('mass of the arms',49.2,46.4,'g','estimated')
if __name__=='__main__': 
    print(len(C)); [print(x['quantity'],'|',x['model'],'|',x['evidence'],'|',x.get('difference'),x.get('difference_percent')) for x in C]
    print(json.dumps(R)[:300])
