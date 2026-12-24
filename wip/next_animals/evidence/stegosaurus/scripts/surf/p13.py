# recommendation: plates, spikes, small armour, face, feet, colours, setting, frames
from common import *
from colours import C,lab,hx
from p11 import PER
from p12 import REC
import json,math
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; F=E+'figures/'; W=E+'work_surface/'
SO='NHMUK PV R36730 (Sophie), Stegosaurus stenops'
FE=json.load(open(W+'feet_plan.json')); SPK=json.load(open(W+'spike_horn.json'))
def col(k): return dict(name=k,srgb=[round(v,3) for v in C[k]],hex=hx(C[k]))
# ---------- frames
def world(x,z,y=0.):   # my head axes (scan of the mount) -> pose of skeleton.json, metres
    X,Z=351+1.03*x,-32+1.03*z; a=math.radians(20); return [round(2.483+(X*math.cos(a)+Z*math.sin(a))/1000,3),round(1.03*y/1000,3),round(1.239+(-X*math.sin(a)+Z*math.cos(a))/1000,3)]
REC['frames']=dict(
    body='Pose of the bone part (skeleton.json): metres, x forward from the hip joint, y to the left, z up from the ground. Outlines region_NN and fold_NN use x and z in mm.',
    head='Outlines plan_* and sophie_* of the head: mm, origin at the foremost bone point of the upper jaw as scanned, x forward (so everything lies at negative x), y up. Into the head axes of skeleton.json (origin neck joint, head brought to 375 mm): X = 351 + 1.03 x, Z = -32 + 1.03 y. Into the world with the head 20 degrees beak down: world x = 2.483 + (X cos20 + Z sin20)/1000, world z = 1.239 + (-X sin20 + Z cos20)/1000.',
    plates='Outlines plate_NN_living_horn: same axes as plate_NN_side of skeleton.json; place them with base_middle_bone, forward_unit and up_unit given there.',
    spikes='Outlines spike_*_living_horn: x toward the front edge, y along the spike from the lowest bone point; place them with base and direction of skeleton.json.',
    feet='Outlines plan_sole_* and plan_hoof_*: RIGHT feet seen from above, mm, x forward, y to the left of the animal = inner side; the rear end of the sole is x = 0. Mirror y for the left feet. Under the recommended pose the rear end of the hind sole lies at world x = -0.205, that of the fore sole at world x = 1.118; the middle of the sole 285 mm (hind) and 270 mm (fore) beside the midline. Turn the whole foot 20 degrees outward (10-35, movement.json); in the outlines the middle toe points straight forward.',
    left_and_right='Left and right are those of the animal. Plates with even numbers stand in the left row, odd numbers in the right row (as skeleton.json). Outer face of a plate = the face turned away from the midline.')
def ball():   # eyeball centre: 22 mm inward from the middle of the rim, along a direction that points 22 degrees forward of sideways
    a=math.radians(22); return world(-221-22/1.03*math.sin(a),26,60-22/1.03*math.cos(a))
# ---------- plates
_g=json.load(open(E+'work_surface/plate_gaps.json')); GAP={a:{k:dict(bone=v[0],horn=v[1]) for k,v in sorted(b.items(),key=lambda x:x[1][1])[:3]} for a,b in _g.items()}
con('which vertebra carries which plate','movement.json (state of 21:30 UTC, plates_and_motion): 1 C3, 2 C4, 3 C5, 4 C6, 5 C8, 6 C11, 7 C13, 8 D2, 9 D4, 10 D7, 11 D11, 12 S1, 13 Cd4, 14 Cd9, 15 Cd13, 16 Cd19, 17 Cd24, 18 Cd30, 19 Cd34','skeleton.json (state of 21:25 UTC, over_vertebra), after the plates were moved to the places where they were found: 1 C2, 2 C3, 3 C4, 4 C5, 5 C5, 6 C7, 7 C9, 8 C11, 9 D1, 10 D5, 11 D9, 12 D13, 13 Cd3, 14 Cd10, 15 Cd16, 16 Cd22, 17 Cd27, 18 Cd31, 19 Cd33','Use the list that fits the places you give the plates: with the recommended places it is the one of skeleton.json. The list of movement.json and its gaps between plates 13 and 14 belong to the older places and to the smaller museum replica of plate 14. My gaps (plates, gaps_with_horn) use the new places.')
AB=sum(q['free_area_bone_m2'] for q in PER); AH=sum(q['free_area_living_m2'] for q in PER)
def cross(P,y):
    xs=[a+(q-a)*(y-b)/(d-b) for (a,b),(q,d) in zip(P,P[1:]+P[:1]) if (b-y)*(d-y)<0]; return min(xs),max(xs)
for q in PER:   # where the horn leaves the skin, and how far it spreads beyond that line
    P=OUT['plate_%02d_living_horn'%q['plate']]['points']; s0=q['skin_line_above_lowest_bone_mm']; a,b=cross(P,s0+.01); up=[p for p in P if p[1]>=s0]
    q.update(length_at_the_skin_mm=round(b-a),front_edge_beyond_the_skin_line_mm=round(max(p[0] for p in up)-b),rear_edge_beyond_the_skin_line_mm=round(a-min(p[0] for p in up)))
def zone(name,where,k,relief,rough,status,reason,source,**kw):
    d=dict(zone=name,where=where,colour=col(k) if isinstance(k,str) else [col(q) for q in k],relief=relief,roughness=rough,status=status,colour_status='chosen',reason=reason,source=source); d.update(kw); return d
LINES='shallow grooves from base to tip, each 20-30 mm long, 2-4 mm apart, at most 0.5 mm deep, finer ones 1-1.5 mm apart between them'
REC['plates']=dict(
    what_was_what='Everything above the collar is horn: smooth, without scales, folds or waves. Skin only on the lowest 20-40 mm (collar) and on the part inside the back.',
    why_horn='Impression on a plate of Hesperosaurus (flat, smooth, low parallel lines, 200 cm2 on the upper part of the plate) and dense parallel vessel grooves on the bone, as under cattle horn and beaks. The authors call it an interpretation by exclusion, not a proof.',
    how_much_larger_than_bone=dict(rule='apex +0.085 x bone height, at least 8 and at most 55 mm; front and rear edges +0.030 x bone height, at least 4 and at most 15 mm; finger gaps of the bone edge bridged by one smooth line; faces +3 mm (plates 1-6, 17-19) or +4 mm (7-16) on each side',result='visible area of one face of all plates %.2f m2 of bone, %.2f m2 with horn (+%.0f per cent)'%(AB,AH,100*(AH/AB-1)),
        defensible='apex 0 to +33 per cent. Lowest: the horn only bridges the bone fingers. Highest: the longest spines of Borealopelta. Middle: Gilmore and Lull drew 13-14 per cent; median of Borealopelta 11 per cent, most plates lower',status='chosen',reason='no plate of any stegosaur shows where the horn ended; the bone fingers with gaps up to 65 mm deep at the apex show that the living edge lay at least at their tips',source='Maidment2015, Gilmore1914, Brown2017peerj, CT2010'),
    edge='Thickness of a large plate, measured inward from the living edge: 0 mm: 2.5 (edge radius about 1.25); 5: 5; 15: 9; 30: 12; 45 and more: bone + 8. Small neck and tail plates: 0: 2; 4: 4; 10: bone + 6. The outer 4-15 mm in front and behind and 8-52 mm at the apex are pure horn, faintly see-through against the sun. Edge line smooth, with a few shallow waves 30-80 mm long and 1-3 mm deep, no teeth and no notches.',
    base='The bone goes 24-111 mm into the back (lowest fifth of the big plates). The big plates spread above the skin like a leaf on a broad stalk: on plates 7-16 the front edge reaches 9-114 mm and the rear edge 27-136 mm beyond the line where the plate enters the back, widest 43-146 mm above it in front and 76-200 mm behind (13, 14 and 16 lean back so far that their upper rear corner, 270-470 mm up, reaches furthest); plates 1-6 and 17-19 hardly spread (0-38 mm). Numbers for each plate in per_plate. The skin rises as a collar of 20-40 mm, with two rows of larger scales and two or three small folds, and ends on the horn with a thin lip.',
    zones=[
      zone('collar','skin, 20-40 mm high on both faces and round the front and rear ends','collar','scales 8 mm (5-12), 0.9 mm high; two or three folds parallel to the foot, 6-12 mm apart, 2-4 mm deep',.75,'chosen','scales next to armour are larger in Borealopelta; rough bone below','Brown2017cb, Maidment2015',horn_mm=0),
      zone('base band','0-15 per cent of the free height','plate_base','thin horn edge over the skin 1-2 mm thick; '+LINES+', half hidden under dust',.60,'chosen','bone here has lumps and pits 15-40 mm across, so the horn is thinner and duller','Maidment2015, CT2010',horn_mm=2.5),
      zone('centre, outer face','15-75 per cent of the free height',['plate_centre','plate_streak'],LINES+'; besides very low swells (up to 0.5 mm) over the strong vessel grooves, 8-25 mm apart, that rise slightly backward and fan out toward the apex; dark streaks 8-25 mm wide follow them and fade upward',.48,'chosen','lines measured on Hesperosaurus, groove distances on Sophie and USNM 4714; the swells and streaks are my reading','CT2010, Maidment2015, Gilmore1914',relief_status='estimated',horn_mm=4),
      zone('centre, inner face','as before, face toward the midline',['plate_centre_inner','plate_streak'],LINES,.45,'chosen','less sun, dust and rubbing: about 10 per cent darker, cleaner, streaks clearer','CT2010',relief_status='estimated',horn_mm=4),
      zone('upper zone','75-100 per cent of the free height without the edge','plate_upper',LINES+', closer together',.42,'chosen','older horn, thinner bone: paler and smoother, as toward the edge of turtle scutes','CT2010',relief_status='estimated',horn_mm=4),
      zone('edge band','outermost 6-24 mm (0.04 of the bone height) of front, rear and apex',['plate_edge','plate_rim'],'lines run out over the edge; outermost 3 mm = rim, rubbed smooth, a few nicks of 1-3 mm',.38,'chosen','pure horn beyond the bone; pale edges are plain in turtle scutes and cattle horn','CT2010',horn_mm='all'),
      zone('small plates of the neck (1-6) and tail end (18-19)','whole free part; colour half way between the two',['plate_base','plate_centre'],'lines 2-3 mm apart, 0.3 mm deep; edge band only 4-8 mm wide in plate_upper',.55,'chosen','coarse bone without clear vessel grooves (plates 1-4): no strong streaks','Maidment2015',horn_mm=3)],
    never='No red veins, no blushing, no scales, no bone texture, no holes, no pattern of eye spots, no evenly spaced spikes along the edge.',
    gaps_with_horn=dict(standing='no plate touches another; smallest gap of the horn 18 mm (plates 1 and 2), 24 mm or more from plate 5 on',smallest_gap_mm=GAP,
        rule='With the horn on, two pairs limit the movement. Neck: raise it by at most half of the limits of movement.json (then 11 mm between 6 and 8, 12 mm between 7 and 9; at the full limit only 1 mm), and do not raise it while it is bent fully to the left (6 and 8 touch). Tail: any bend to the side is free (15 mm or more), but raise it by at most 1 degree per joint while it is bent fully to one side (at 2 degrees 4 mm between 13 and 14 on the left bend, 9 mm between 17 and 18 on the right bend).',
        how='my own computation (scripts/surf_gaps.py): living outlines with thin edges, each plate turned with the vertebra under its base (over_vertebra in skeleton.json), joints half way between the vertebra middles, limits of movement.json',status='estimated',source='Maidment2015'),
    per_plate=PER,picture=F+'plan_plate_horn_outlines_NHMUK_R36730.png',status='chosen',source='Maidment2015, CT2010, Brown2017peerj, Gilmore1914, Saitta2025pre')
# ---------- spikes
REC['spikes']=dict(
    cover='horn sheath over the whole free part; none has ever been found, so size and shape are chosen',
    how_much_longer='lost bone tip 30 mm (20-35, estimated on the photograph) plus 90 mm of horn beyond the bone (24-26 per cent of the bone); whole length from the lowest bone point 490 / 487 mm (front pair, left / right) and 470 / 466 mm (rear pair); free length 426-430 mm',
    defensible='horn beyond the bone 40-130 mm: Gilmore and Lull drew 10-11 per cent (about 40 mm); the law of Borealopelta gives 105-132 mm (one spike: 33-430 mm), its neck pieces alone 57-62 mm',
    thickness='horn 3 mm at the foot, 5 mm at half length, all horn in the last 90 mm',
    shape={n:dict(whole_length_mm=round(q['total']),leaves_the_skin_at_mm=round(q['skin']),free_length_mm=round(q['free']),width_front_to_back_mm_at_2_25_50_75_95_percent=q['widths'],living_outline='spike_%s_living_horn'%n) for n,q in SPK.items()},
    side_to_side='0.66-0.85 of the width front to back on the front pair (bone 61 : 92 near the foot, 47 : 56 at half length), round above two thirds of the length; the rear pair oval all the way',
    keel='front pair: blunt keel on the front edge from the skin to half of the length, 5 mm higher than the bone, edge radius 3 mm; rear pair: none',
    tip='round point of 5 mm radius, polished; not needle-sharp',
    zones=[
      zone('collar','skin 20-30 mm high','collar','scales 8 mm (5-12); two or three rings 8-12 mm apart, 2-3 mm deep',.75,'chosen','as at the plates','Brown2017cb, Maidment2015',horn_mm=0),
      zone('foot','0-30 per cent of the free length','spike_base','lengthwise lines 2.5-3.4 mm apart, 0.5 mm deep, stronger ones 6-8 mm apart; two or three faint growth steps across, 0.5 mm high',.50,'chosen','spacing of the lines measured on the bone of Sophie; the horn repeats it (cattle horn)','Maidment2015, Hieronymus2009',relief_status='estimated',horn_mm=3),
      zone('middle','30-70 per cent','spike_middle','lines fade to 0.2 mm; surface even',.42,'chosen','pale long spines in Borealopelta','Brown2017cb',horn_mm=5),
      zone('tip','70-100 per cent','spike_tip','polished, fine scratches lengthwise, no lines',.28,'chosen','dark tips as in cattle, buffalo and rhinoceros horn','Brown2017cb',horn_mm='all in the last 90 mm'),
      zone('keel of the front pair','front edge, foot to half length','spike_base','smooth, a few nicks of 1-2 mm',.40,'chosen','bone ridge there; Mallison: may have carried a horn keel','Maidment2015, Mallison2011',horn_mm=5)],
    wear='tips a little rounded and polished; no broken, bent or healed spike on this animal (about 10 per cent of 51 Stegosaurus spikes studied are hurt; nothing of the kind is reported for Sophie)',
    picture=F+'plan_spike_horn_outlines_NHMUK_R36730.png',status='chosen',source='Maidment2015, Gilmore1914, Brown2017peerj, Mallison2011, Saitta2025pre')
# ---------- small armour
REC['small_armour']=dict(
    put_it_on=True,why='five other individuals of S. stenops have it (USNM 4934, 4936, 7615, 7947, DMNH 2818); none was found with Sophie, and the authors leave open whether she had it',
    where='one pavement from between the lower jaws over the throat and down the SIDES of the neck, from the foot of the neck plates to one fifth above the lower line, back to the shoulder; thinning out on the under side and toward the shoulder; further back only single ones (beside vertebrae 10, 11 and 16 in USNM 4934)',
    nowhere_else='no bone in the skin of flanks, hips, thighs, tail: nothing between the left ribs and the plates of USNM 4934',
    each='flat pitted face outward, domed side inward; median 13.4 mm (8-21), a few up to 35 mm; 3,200 per m2; 46 per cent of the area; gaps 2-6 mm; about 530 on each side of the neck and 30-40 on each half of the throat',
    look='each covered by one scale of the same outline, flat, slightly pitted, 1.8 mm above the small scales; not beads, not spikes; colour neck_ossicle on throat ground',
    places='outline ossicles_neck_USNM4934: 116 true places and ellipses (seen from inside: mirror x); outline ossicles_outer_USNM7615: 23 true shapes from outside',
    status='chosen (that Sophie had them); measured (size, packing, face outward) on USNM 4934 and 7615; estimated (one scale on each)',source='Gilmore1914, Maidment2015, Xing2008, Arbour2014')
# ---------- face
bw=[(6,37),(10,44),(20,49),(30,52),(50,58)]
REC['face']=dict(
    beak=dict(upper='horn over both premaxillae with a lower and an upper arm: along the jaw edge back to 60 mm behind the bone tip (just before the first tooth, which stands about 73 mm behind the tip on this head by the bone part, 52 mm by the proportions of the type), above the nostril back to 55 mm, and only 31 mm behind the tip right before the nostril; outline plan_beak_upper_horn',lower='horn over the predentary and 5-10 mm onto the lower jaw, back to about 67 mm behind the upper tip; its upper edge hides 5-7 mm inside the upper horn when the mouth is closed; outline plan_beak_lower_horn',
        thickness='3 mm over the bone on the sides, 6-8 mm below the bone edge, 7 mm before the tip',width_mm={'%d mm behind the bone tip'%a:round((b+6)*1.03) for a,b in bw},width_note='bone width of the scan + 2 x 3 mm horn, brought to a head of 375 mm',edge='cutting edge 1.5 mm radius, slightly wavy, a shallow notch in the middle at the very front (12-13 mm wide, 8 mm deep in the bone, half filled by horn)',surface='smooth, fine lines from the skin to the edge 1.5-3 mm apart, 0.2 mm deep, a few worn nicks; roughness 0.40',not_along_the_jaw='no horn along the toothed part of the jaws: the claim of 1999 rests on a crushed skull',status='chosen',reason='only the front of both jaws is toothless and pitted; the one published model (Lautenschlager 2016) shows the same extent',source='Gilmore1914, Lautenschlager2016, Reichel2010, Buchholz2001',defensible='rear end 45-75 mm behind the tip'),
    mouth=dict(line='outline plan_mouth_line: from the beak back to 181 mm behind the tip: 8-20 mm behind the last tooth (173 mm behind the tip by the bone part, 162 by the proportions of the type) and about 140 mm before the jaw joint; corner at world '+str(world(-176,-20,50)),closed='mouth closed: no tooth, no gum and no tongue to be seen',open='teeth 4-9 mm inside the outer face of the cheek bone (scan of Sophie, bone part), small, leaf-shaped, about 5 x 5 mm, in one row behind the beak; seen only when the mouth is open wider than about 15 degrees',lips='low soft edge of small scales over the teeth, like a tortoise behind its beak or a lizard; no fleshy lips with muscle',
        cheek='skin and a firm band close the gap between cheek bone and lower jaw behind the teeth; beside the teeth a fold of skin without muscle, almost flat, filling the step of 4-9 mm between cheek bone and teeth',tongue='broad, thick, short, dull pink-brown; long hyoid bones (174 mm in USNM 4935) made one author think of a tongue that could be stretched out: not needed with a closed mouth',status='chosen',reason='for a fold: teeth set far in; against muscle: no living reptile or bird has a cheek muscle',source='Sanchez2025, Witmer1998press, Nabavizadeh2020, Sharpe2025, Gilmore1914'),
    nostril=dict(place='lower front corner of the bony opening, right behind the horn; middle at world '+str(world(-43.5,12.5,24)),size='15 x 13 mm on this head, slit-like oval, long axis up and back; the rest of the bony opening (49 x 23 mm) is covered by skin with a shallow dent',status='estimated',reason='rule of Witmer for living animals',source='Witmer2001, Maidment2015'),
    eye=dict(ball_mm=50,ball_range_mm=[40,58],middle_of_the_bony_rim_world=world(-221,26,60),ball_centre_world=ball(),ball_centre_how='22 mm behind the plane of the bony rim, square to it: the ball (radius 25) then stands 3 mm out of the rim; in my head axes x = -229, y = 26, 40 mm beside the midline',lid_opening_mm=[35,24],iris_mm=30,pupil='round, 10 mm (bright shade); 7 mm in full sun; a slightly upright oval is as defensible',iris_look='brown amber with a darker outer ring that fades in, fine radial threads, no hard rings; white of the eye not visible',faces='22 degrees forward of straight sideways, level',depth='cornea 3 mm outside the plane of the bony rim, 4-6 mm inside the outer edge of the brow scales; the brow shades the upper third',lids='thick, 5-6 mm, dark rim 1.5-2 mm wide and moist; lower lid larger; third lid hidden in the front corner',brow='low knobbly ridge of three rough scales, no free bar, no gap',ring_of_bone='none was found in the type; nothing of it would be seen',status='ball estimated, rest chosen',reason='socket 69-75 x 48-55 mm; bird rule 1.34 x^0.87 gives 55 mm, taken down because the socket is only 48-55 mm high',source='Maidment2015, Herne2026, Gilmore1914',warning='The head on the mount has too short a face before the eye. If the face is lengthened to the proportions of the type (front rim of the socket 210-215 mm behind the tip), move eye, brow and mouth corner back by the same amount.'),
    ear=dict(place='world '+str(world(-343,22,66)),look='shallow oval dent 10 x 14 mm with a dull skin drum 3-5 mm deep, no hole, no flap',status='estimated (place), chosen (look)',source='Maidment2015'),
    throat='slightly hanging skin between the lower jaws, 15-25 mm below the bone at the middle, with the pavement of flat scales; no sack',
    picture=F+'overlay_recommended_face_on_scan_NHMUK_R36730.png',status='chosen',source='see the parts')
con('how far the upper teeth stand inside the face','10 mm or more, a character of most stegosaurs (Sanchez-Fenollosa and Cobos 2025)','4-9 mm behind the outermost point of the cheek bone on the scan of the head of Sophie (bone part, skeleton.json, SK_teeth_inset)','Use the scan for this head. The step is then so small that skin can run nearly straight over it: no puffed cheek.')
# ---------- feet
HO=dict(hind_III=dict(length=80,width=68,height=48),hind_II=dict(length=84,width=68,height=50),hind_IV=dict(length=72,width=62,height=44),fore_II=dict(length=72,width=72,height=50),fore_I=dict(length=68,width=70,height=48))
REC['feet']=dict(
    hind=dict(sole='outline plan_sole_hindfoot_right: 380 x 285 mm (length 350-400, width 250-300)',toes='three short blunt toes (II inner, III middle, IV outer), free for 60-80 mm in front of the sole; II and III clear, IV weaker, 58 mm further back and turned 16 degrees outward',heel='one broad soft pad under the slanting foot bones, 45-60 mm thick, rear edge upright like an elephant heel; bulges by 5-10 mm under load',hooves='outlines plan_hoof_hind_right_digit_II, III, IV; side view plan_hoof_hind_III_side'),
    fore=dict(sole='outline plan_sole_forefoot_right: 177 x 270 mm (length 150-190, width 240-300), half moon, hollow behind by 30-35 mm',toes='all five hand bones stand upright in a half ring inside one common cover, like a column; no free fingers',hooves='only two, on digits I and II, on the inner front side; I sits 10-20 mm above the ground because its hand bone is shorter (61 : 84 and 91 : 106 mm), so it hardly prints (2 of 49 prints); digits III-V show only as soft swellings of 3-5 mm'),
    hoof_size_mm=HO,hoof_range='hind length 70-95, width 62-80; fore 65-85 both ways',hoof_from='bone of Sophie 73 and 68 mm long, 49-50 wide at the joint (outline 70 x 52 x 34) plus 8 mm of wall on the sides, 10 in front, 14 under the bone; fore hooves: bone about 66 x 64 mm, half way between USNM 7401 (51 x 44, young) and USNM 4937 (81 x 84), since no hand bone of Sophie is known',
    hoof_shape='low, blunt, broad: a rounded spade from above, a wedge with a convex top from the side; seen from the side the top falls 15-25 degrees over the front half, then turns down 45-50 degrees and ends nearly upright in the lowest 20 mm; ground edge worn blunt, radius 4-6 mm; the skin covers the rear 25 mm on top; two to four growth steps parallel to the skin edge 6-10 mm apart, 0.5 mm high; fine lines from skin to edge 1 mm apart; roughness 0.60',
    not_this='no claws, no long nails, no pointed toes, no hoof on hand digits III-V, no fourth toe on the hind foot',
    skin='sole and edge: regions 32 and 33 of the skin map; the toe ends are smooth horn; behind the middle toe a cross fold of skin 15-20 mm wide (bulge in two casts)',
    print_in_mud='hind 38 x 28.5 cm, 2-5 cm deep; fore 18 x 27 cm in front of it and a little further out',
    picture=F+'plan_feet_and_hooves_NHMUK_R36730.png',status='estimated (size of hooves and soles, which digits), chosen (details)',source='Gilmore1914, Maidment2015, Guillaume2022, Castanera2024, Mateus2011, Benz2005',defensible='horn of the hoof up to 2.1 times the bone (Edmontosaurus) is the upper limit')
SC='mm; right foot from above; x forward, y to the left of the animal (inner side); x = 0 at the rear end of the sole'
for n,P in FE.items():
    side=n.endswith('_side'); OUT[n]=dict(source='my plan: hoof bones of Sophie (Maidment2015 Fig. 76) and foot casts (Guillaume2022, Mateus2011, Castanera2024)',figure=F+'plan_feet_and_hooves_NHMUK_R36730.png',scale='mm; side view, x forward, y up, 0 = ground' if side else SC,points=P,status='chosen',note='hoof with its horn, seen from the side; the rear 25 mm are under the skin' if side else ('sole with all soft parts and hooves' if 'sole' in n else 'hoof with its horn, seen from above, in the axes of the sole'))
fig(F+'plan_feet_and_hooves_NHMUK_R36730.png','soles of the right feet from above with the hooves, and a hoof from the side with the bone inside','plan for the feet (chosen); outlines plan_sole_* and plan_hoof_*')
m('hoof_III_recommended','hoof of the middle toe with its horn: length x width x height','80 x 68 x 48 (70-95 x 62-80 x 42-55)','mm',SO,'Maidment2015, Benz2005','','estimated','bone outline of Fig. 76 (70 x 52 x 34 mm) plus 8 mm of wall on each side, 10 in front and 14 under the bone (elephant nail wall 4-7, sole 14 mm)','')
m('hoof_I_height','first hand digit: how much higher its hoof sits than that of the second','10-20','mm',SO,'Gilmore1914','p. 77 table','estimated','hand bone I : II = 61 : 84 mm (USNM 7401) and 91 : 106 mm (USNM 4937), so 15-23 mm shorter; part of it is made up by the soft pad','')
# ---------- colours
L=[]
def c(k,region,analogue,reason):
    v=lab(C[k]); L.append(dict(name=k,region=region,srgb=[round(q,3) for q in C[k]],hex=hx(C[k]),L_star=v[0],chroma=v[1],hue_deg=v[2],reflectance_percent=v[3],range=[[round(q*.82,3) for q in C[k]],[round(min(1,q*1.18),3) for q in C[k]]],status='chosen',analogue=analogue,reason=reason))
RH='black rhinoceros and giant tortoise'
c('back_strip','back beside the plates, top of the neck and of the tail root',RH,'darkest part of the body: dark above, pale below (Borealopelta, Psittacosaurus)')
c('back','back and upper flank above 0.72 of the trunk height',RH,'reddish brown as in the only armoured relative with pigment traces')
c('flank','middle of the flank, hip, shoulder',RH,'reflectance 10 per cent, inside the 4-20 per cent of the shells of wild turtles')
c('flank_low','low flank, upper edge of the belly',RH,'the change to pale lies low on the side, as in Borealopelta and Psittacosaurus')
c('belly','belly','pale under side of a tortoise','reflectance 24 per cent, as the pale throat of turtles (20-25)')
c('leg_upper','thigh and upper arm, outer side',RH,'no sharp change from the flank')
c('leg_lower','shin, forearm',RH,'a little darker and greyer downward: stained by mud')
c('foot_skin','feet','elephant feet','dark, grey-brown')
c('leg_inner','inner sides of the legs, groin, armpit','under side of a tortoise','continues the pale under side')
c('head_mask','snout behind the beak, brow, top of the head','face of Psittacosaurus','the darkest part of that animal is the face')
c('cheek','cheek and side of the lower jaw','as the flank','passes from the mask to the throat')
c('throat','throat, under side of the neck: skin between the flat scales','wood turtles and Emydoidea (pale throat)','pale throat below a dark head is common in turtles; it also shows the pavement')
c('neck_ossicle','flat scales over the bony grains','horn scales of a tortoise leg','a little greyer and darker than the skin between them, worn tops')
c('large_scale','large domed scales on back, flank, shoulder and arm','as the ground around them','about 8 per cent darker than the flank, with a slightly worn top; never bright buttons')
c('tail_under','under side of the tail to its middle','as the low flank','')
c('tail_end','end of the tail round the spikes','as the back','dark ground sets off the pale spikes')
c('collar','skin collar at plates and spikes','skin at the foot of a cattle horn','darker, moist and dusty in the folds')
c('plate_base','lowest 15 per cent of the plates; whole neck plates','base of hawksbill turtle scutes','youngest, thinnest horn over dark skin')
c('plate_centre','centre of the outer face','hawksbill turtle scutes (amber brown with dark rays)','horn coloured by brown pigment in itself; warm but not bright')
c('plate_streak','streaks along the vessel grooves','dark rays in hawksbill turtle scutes','8-25 mm wide, broken, fading upward')
c('plate_upper','upper quarter','cattle horn','older, paler horn')
c('plate_edge','edge band','pale edges of turtle scutes','pure horn without bone behind it')
c('plate_rim','outermost 3 mm','worn edge of a cattle horn','rubbed and see-through; the brightest place of the animal')
c('plate_centre_inner','centre of the inner face','as the outer face','about 10 per cent darker')
c('spike_base','lowest third of the spikes','base of African buffalo horn','')
c('spike_middle','middle of the spikes','cattle horn; the pale long shoulder spines of Borealopelta','the longest spines of the relative were clearly paler than the body')
c('spike_tip','upper third','dark tips of cattle horn','dark pigment makes horn harder and is common at tips')
c('hoof','hooves','black rhinoceros','dark grey-brown horn, dust in the lines')
c('hoof_rim','worn lower edge of the hooves','black rhinoceros','2-4 mm, scraped pale')
c('beak','horn beak','giant tortoise','dark brown-grey')
c('beak_edge','cutting edge of the beak','giant tortoise','2-3 mm, worn pale')
c('iris','iris','tortoises and many large birds','brown amber; no colour is known')
c('iris_rim','outer part of the iris','as before','fades in over a third of the radius, no line')
c('pupil','pupil','','')
c('lid_rim','lid edge','black rhinoceros','moist, dark')
c('nostril','inside of the nostril','','moist, roughness 0.35')
c('mouth','inside of the mouth, tongue','tortoise','dull pink-brown; only with an open mouth')
c('dust','dry dust on the back, plate bases, large scale tops','','opacity 0.10-0.25 in patches')
c('mud_dry','dried mud on the legs','olive-green clay of the find spot','up to 0.15-0.30 m above the ground, with a ragged upper edge')
c('mud_wet','wet mud on hooves and soles','olive-green clay of the find spot','roughness 0.25-0.35')
REC['colours']=dict(table=L,what_is_known='Nothing is known of the colour of any stegosaur. All colours are chosen.',reading='sRGB 0-1 of the bare surface without light and shade. range = darkest and lightest defensible value with the same hue; brown can also turn toward olive or grey: hue 57-95 degrees, chroma 6-26 for the skin.',grounds='1. Borealopelta (same mass, armoured): reddish brown pigment, dark above, pale below, longest spines pale. 2. Psittacosaurus: dark face, change of tone low on the side, spots only on the limbs. 3. Turtles: measured reflectance 4-20 per cent for dark shells and skins, 20-25 per cent for pale throats. 4. Living plant eaters above 1 t are nearly even in tone.',
    source='Brown2017cb, Vinther2016, Rowe2017, Saitta2025pre',picture=F+'plan_colours_side_NHMUK_R36730.png',status='chosen')
REC['colour_pattern']=dict(
    height_rule='h = height on the trunk between the belly line (0) and the ridge of the back (1), at each place along the body. h above 0.93: back_strip. 0.72: back. 0.50: flank. 0.30: flank_low. below 0.14: belly. Pass from one to the next smoothly and move the borders up and down by about 0.03-0.05 at random over lengths of 60-200 mm.',
    saddles='four to six vague darker saddles over back and upper flank, 0.2-0.4 m wide, at most 15 per cent darker, with frayed lower ends; none under a sharp line',
    head='dark mask on snout, brow and top of the head; pale throat; soft change across the cheek along the mouth line',
    legs='outer sides as the flank, darker downward; faint mottling on the thigh, at most 10 per cent contrast (Psittacosaurus has spots there); inner sides pale',
    tail='pale below to its middle; the last quarter dark all round',
    plates='both faces of the same kind; outer face warmer and dustier, inner about 10 per cent darker; streaks from base to edge; pale edge; no two plates alike: vary the mean tone by 4-6 per cent and the streaks at random',
    dirt='dust on back, plate bases and brow; olive-grey mud on the legs to 0.15-0.30 m, thickest behind; fresh mud on soles and hooves; a rubbed cleaner patch on the flank',
    not_this='no stripes with sharp edges, no spots in rows, no bright red, blue or green, no eye spots on the plates, no scars',
    alternatives='equally defensible: a nearly even grey-brown animal (as living rhinoceros and elephant); plates in one tone with the body; or much stronger show colours in the plates (yellow to orange horn as in hornbills), since the plates are thought to be for show',
    status='chosen',source='Brown2017cb, Vinther2016, Saitta2015, Saitta2025pre',seams='darkest seams 0.55-0.70 of the tone of the scale top, broken net, only the darkest 2 per cent of the surface')
REC['roughness']=dict(values={'ground scales, top':.60,'grooves and folds':.80,'large scales, top':.50,'flat neck scales, top':.52,'soles':.75,'collars':.75,'plates centre':.48,'plates upper':.42,'plate edge':.38,'spike foot':.50,'spike middle':.42,'spike tip':.28,'beak':.40,'beak edge':.32,'hooves':.60,'hoof rim':.45,'eye (wet)':.05,'lid rim':.35,'nostril inside':.35,'wet mud':.30,'dry mud':.90,'dust':.95},metal=0,see_through='only the outermost 10-50 mm of the large plates, faintly, warm amber, when the sun stands behind them',status='chosen',reason='carried over from the finished Triceratops of this project, horn a little smoother toward tips and edges')
fig(F+'plan_colours_side_NHMUK_R36730.png','recommended colours on the recommended pose, right side, without light','plan for the colours (chosen); numbers in recommendation.colours')
# ---------- setting
def sun(dec): return round(90-47+dec)
REC['setting']=dict(
    place='Red Canyon Ranch Quarry near Shell, Big Horn Basin, Wyoming; then about 47 degrees north (50 N for central Montana on the map used by Richmond, the quarry 2.5 degrees further south)',age='Morrison Formation, Tithonian, about 150 million years ago',
    scene='edge of a shallow pond, a cut-off bend of a river, in a clearing of a tall river forest; the animal stands on damp mud beside the water, the forest wall 40-80 m behind it',
    ground='smooth olive-grey to olive-brown mud, wet at the water, cracked and paler where it dries; thin sheets of pale fine sand with ripples; rolled mud lumps; dark plant litter; open river mussels at the water line',ground_colours=[col('mud_wet'),col('mud_dry')],
    plants=[dict(name='giant araucarias (Araucaria delevoryasii)',size='65-78 m high, trunks 1.2-1.5 m thick at breast height, straight, no branches on the lower 7-8 m',look='bark in small plates, crown high up, twigs like cords with small overlapping scale leaves; round cones fall apart on the ground',status='measured (size, in the same basin, 41 km away)',source='Gee2025'),
        dict(name='ferns',size='0.3-1.0 m, in patches, the main low cover',status='chosen (size); measured (that they are there)',source='Richmond2023, NPSmorrison'),dict(name='tree ferns',size='2-4 m, few, in the shade',status='chosen (size)',source='NPSmorrison, Gorman2007'),dict(name='horsetails',size='0.5-1.5 m, dense stands with their feet in the water',status='chosen (size)',source='NPSmorrison, Gorman2007'),
        dict(name='cycads and bennettites',size='trunks 0.3-1.5 m, stiff feather leaves 0.5-1.5 m',status='chosen (size)',source='NPSmorrison, Gorman2007'),dict(name='ginkgo relatives',size='small trees 5-15 m at the forest edge',status='chosen (size)',source='NPSmorrison'),dict(name='mosses and low cover',size='cushions on wet mud and logs',status='chosen',source='NPSmorrison, Gorman2007')],
    not_this='no grass, no flowers, no broad-leaved trees, no palms, no desert',
    light=dict(text='late morning in early summer, sun 45-50 degrees high from behind the viewer to one side, thin high haze, warm humid air, soft shade; or bright shade at the forest edge, which fits the low change of tone on the flank',highest_sun_deg={'midsummer':sun(23.4),'spring and autumn':sun(0),'midwinter':sun(-23.4)},status='chosen; heights of the sun computed for 47 N with the tilt of today'),
    season='no hard winter: the wood of the trees shows no true growth rings; more than 1,200 mm of rain a year in this northern part',
    animals='if any, far off: Camarasaurus, young diplodocids, Allosaurus, Othnielosaurus (all from the Howe-Stephens Quarry), turtles and crocodile relatives at the water',
    status='estimated (kind of place, plants), chosen (scene)',source='Maidment2015, Gee2025, Richmond2023, NPSmorrison, Gorman2007, CT2010',other_view='for the south of the formation: warm, half-dry plain with ferns and few trees (see conflicts)')
# ---------- about
import common
common.ABOUT=dict(
    animal='Stegosaurus stenops, the individual NHMUK PV R36730 ("Sophie"), 5.8 m long, about 1.56 t',
    part='skin, cover of the plates and spikes, small armour, beak and face, feet, eyes, colour, folds, habitat',
    read_with=['skeleton.json: bones, plate and spike outlines, pose','movement.json: joints and limits'],
    start_here=['recommendation.skin_map: 38 body regions, each with polygon, scale size, relief, grooves, large scales, wrinkles, status and reason','recommendation.plates and recommendation.spikes: zones with colour, relief, roughness, thickness, and one living outline for each plate and spike','recommendation.face, feet, folds, small_armour: places in the pose of skeleton.json','recommendation.colours.table: sRGB values; recommendation.colour_pattern: where they go','recommendation.frames: which axes each kind of outline uses'],
    axes='x forward, y to the left of the animal, z up; in side views the second number is the height. Left and right are those of the animal.',
    units='mm, if nothing else is said',
    words=dict(measured='a paper, its data or a scan gives the number, or I measured it on a figure with a scale bar (then "how" says so)',estimated='scaled from another animal or specimen, read off without a scale, or computed from measured numbers',chosen='no evidence settles it; the defensible range is given beside it'),
    in_short='No skin of Stegosaurus stenops itself is published except the bony grains of neck and throat. The skin of ribs, elbow and sole comes from close relatives, the horn of plates from one impression on a Hesperosaurus, the horn of spikes, all colours and all folds from living animals.',
    built_by='scripts/surface_build.py out of scripts/surf/*.py; pictures by scripts/surf_*.py')
