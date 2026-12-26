"""Part 4 of the pack, surface, choices, common mistakes. Skin map and colours go to the top level, as in the Triceratops pack."""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack']
from lib import *
from part4a import ck
def build():
    F=load('surface.json')['recommendation']; X=load('work_check/fixed.json')['rec']; o={}
    SM=copy.deepcopy(F['skin_map'])
    for q in SM:
        q.update(check='confirmed',check_note='sizes read again in the named source' if q['status']!='chosen' else 'a choice; range and reason seen')
        if q['number']==7:
            q['large_scales'].update(diameter_typical_mm=22,diameter_range_mm=[4,29],spacing_typical_mm=24,spacing_range_mm=[20,29],per_m2=1700,per_m2_range=[1500,3200],about_how_many_on_one_side=round(.4*.2*1700),how_counted='whole patch of 0.4 x 0.2 m on this half; it runs a little onto region 8. The side view shows only about 20 of them',shape='flat top, mostly six-sided, close together like paving stones, small ones between the large in rosettes; slightly pitted in the middle, edge rounded; each lies over one bony grain',ring_of_small_scales='gaps of about 5 mm with one row of small scales')
            q['for_adult_json'].update(large=22,large_range=[4,29],dense=1700,apart=20); q['source']='C98 Gilmore1914'
            q['reason']='Bony grains 4 to 27 mm wide and about 5 mm apart lay in place beside the skull of DMNH 2818 (S. stenops, C98 p. 142); measured on its Fig. 6: median 22 mm, 1,665 per m2, 60 per cent of the area. None were found with this animal: putting them on is a choice. The small scales between them are not known.'
            q.update(check='corrected',check_note='larger and closer than on the neck: 22 instead of 13 mm, after Carpenter 1998 Fig. 6')
        if q['number']==9: q.update(check_note='grains measured again on the plate of Gilmore 1914; putting them on is a choice')
    o['skin_map']=SM; o['colours']=[dict(q,check='confirmed',check_note='a choice; seen in the picture plan_colours_side_NHMUK_R36730.png') for q in copy.deepcopy(F['colours']['table'])]
    R={}; HR=copy.deepcopy(F['skin_map_how_to_read']); HR['axes']='polygons region_NN are in the standing pose of this file: x forward from the hip joint, y = height above the ground, mm; side view, right side of the body. The left side is the same.'; HR['where']='the 38 regions are the list skin_map at the top level of this file'
    R['skin_map_how_to_read']=HR; R['skin_pattern']=ck(F['skin_pattern'],'confirmed','built from measured parts; seen in the picture')
    fo=copy.deepcopy(F['folds']); fo['rule']='Same folds as on a 5 t animal, at two thirds of the distance and two thirds of the depth: (1.68/5)^(1/3) = 0.70, against the Triceratops of 5.9 t 0.66.'; R['folds']=ck(fo,'corrected','factor computed again for 1,680 kg; it stays two thirds')
    sa=copy.deepcopy(F['small_armour']); sa['where']='two zones. THROAT: between and just behind the lower jaws, about 0.4 m long and 0.2 m wide on each side: large close grains. SIDES OF THE NECK: from the foot of the neck plates to one fifth above the lower line, back to the shoulder: smaller ones, thinning out on the under side and toward the shoulder'
    sa['zones']=[dict(zone='throat',like='DMNH 2818 (C98 p. 142, Fig. 6)',median_mm=22,most_mm=[15,28],all_mm=[4,29],per_m2=1700,area_covered_percent=60,gap_mm=5,shape='six-sided, in rosettes',status='measured there, chosen for this animal'),dict(zone='sides of the neck',like='USNM 4934 (G14 pl. 22)',median_mm=13.4,most_mm=[8,21],all_mm=[8,35],per_m2=3200,area_covered_percent=46,gap_mm=[2,6],shape='round to five- or eight-sided, no order',status='measured there, chosen for this animal')]
    sa['each']='flat pitted face outward, domed side inward; about 530 on each side of the neck, about 140 on each half of the throat (0.4 x 0.2 m at 1,700 per m2)'; sa['nowhere_else']='nothing on skull and body: C98 p. 142 sees no evidence for it; single ones beside vertebrae 10, 11 and 16 of the type were probably moved by water (GA20 p. 333). No bone in the skin of flanks, hips, thighs, tail'
    sa['source']='C98 G14 GA20 M15 Xing2008'; R['small_armour']=ck(sa,'corrected','two zones instead of one, after Carpenter 1998')
    R['horn']={'plates':'recommendation.plates.horn','spikes':'recommendation.spikes.horn','beak':'recommendation.face.beak','hooves':'recommendation.feet_on_the_ground.shape'}
    for k in('colour_pattern','roughness','setting'): R[k]=ck(F[k],'confirmed','a choice; seen by the checker' if k!='setting' else 'sources read again; the scene is a choice')
    R['colours_table']='the list colours at the top level of this file (40 named colours, sRGB and hex)'
    # ---- choices
    C=copy.deepcopy(X['choices'])
    fix={'lost plate 14':('19 plates with a plate 14 of 600 x 580 mm after the type, as a separate part','18 plates without it (GA20), see plates.variant_with_18; size 510 x 470 to 690 x 670'),'weight':('about 1,680 kg','1,560 to 2,120 kg; the 1,560 of the main project may stay'),'bony buttons on the neck':('shown in two zones: large on the throat, smaller on the sides of the neck','none (none were found with this animal)')}
    for q in C:
        q['check']='confirmed'
        if q['what'] in fix: q['chosen'],q['defensible']=fix[q['what']]; q['check']='corrected'
    C+=[dict(what='bend of the tail',chosen='139.5 degrees to each side as the limit, 98 for a strike picture',defensible='85 (drawing of Carpenter 1998) to 187 degrees',status='chosen',check='corrected'),dict(what='horn of the plates',chosen='apex + 8.5 per cent of the height (8 to 52 mm), edges + 3 per cent',defensible='0 to 33 per cent at the apex',status='chosen',check='confirmed'),dict(what='horn of the spikes',chosen='40 mm beyond the completed bone tip',defensible='5 to 130 mm',status='chosen',check='corrected'),dict(what='turn of the feet',chosen='20 degrees outward, standing',defensible='10 to 35 degrees',status='chosen',check='confirmed'),dict(what='all colours and patterns',chosen='brown animal, amber plates',defensible='any muted scheme; bright plates are possible',status='chosen',check='confirmed'),dict(what='which way round plates 8, 9 and 10 stand',chosen='as printed in M15',defensible='turned round',status='chosen',check='confirmed')]
    for q in C:
        if q['what']=='tail': q['defensible']='tip 1.3 to 1.9 m'; q['check']='corrected'
    R['choices']=C
    R['common_mistakes']=[
      'All plates of one shape, or in pairs. The 18 found plates are all different; they alternate left and right and lean 5 to 15 degrees outward.',
      'Building plate 13 0.785 m tall. That is its diagonal; standing on its base it is 0.616 m high and 0.584 m long, with horn 0.66 m.',
      'Thick plates. The bone of the found plates is 7 to 32 mm thick at the foot and 2 to 10 mm near the top; living plates are at most 38 mm thick at the foot (41 mm on the chosen no. 14) and end in an edge of 2 to 2.5 mm.',
      'Plates that end on the skin. They sit 24 to 111 mm deep in it.',
      'Largest plates in the middle of the back. The largest stand just behind the hips.',
      'Taking whole bone lengths as joint spacing (0.868, 0.498, 0.450, 0.312 m). Joint to joint it is 0.767, 0.520, 0.355, 0.385 m.',
      'Crouched hind legs. The hind leg is a column, knee 165 degrees.',
      'Front legs spread like a lizard or straight like a post. The upper arm slopes 36 degrees back, the elbow has 135 degrees and points back.',
      'A barrel belly close to the ground. The trunk is 0.88 m deep and 1.04 m wide at the hip joints and 1.0 m deep half a metre in front of them; the lowest place of the belly is 0.70 m above the ground.',
      'Forgetting the hip shelf. The widest place of the animal (1.32 m) is the front end of the hip blades, half a metre in front of the hip joints.',
      'A dragging or a drooping tail. It leaves the hips level, 1.5 to 1.6 m above the ground.',
      'Spikes that point upward. They point back and outward and rise only 25 to 28 degrees.',
      'Spikes far longer than their bone. 440 and 418 mm with horn, 376 to 380 mm of it free.',
      'Head near the ground at rest, or high like a horse. Beak at 1.09 m in a relaxed stand; 1.50 m is the highest reach on four feet.',
      'A longer face than the scan has. Photographs of the skull were taken 30 to 40 degrees from the front.',
      'Cheeks with muscle, lips, visible teeth with a closed mouth, or a big eye. The eyeball is about 50 mm.',
      'Claws, or five free fingers. Three blunt hooves behind (II, III, IV), two in front (I, II), the hand is a column.',
      'Bony studs on flanks and back, or shoulder spines. Bony grains are known from throat and neck only.',
      'Scales large enough to be seen in a picture of the whole animal. They are 4 to 5 mm.',
      'Bending a plate, or hanging it on two bones of a rig. Each plate turns with one vertebra.',
      'Lifting the neck and bending it to the side fully at the same time: plates 6 and 8 cut into each other.',
      'Showing wrist or ankle tilted to the full limit of the rig. More than 8 degrees is a technical margin.']
    R['common_mistakes_note']='numbers of this list come from the tables of this file'
    return o,R
