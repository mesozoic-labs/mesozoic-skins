# statements, conflicts, sources, figures, not_found
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack')
from lib import *; import os
ABS={'Herrero2017','Nabavizadeh2020','Parrish2004','Turner2004','Gorman2007','Hayashi2012','Arbour2014','bakker_gsa2014','SI','ren2008'}; NOT={'Czerkas1999','Gallagher2025','alexander_formula'}
def st(topic,statement,evidence,source,status,check='confirmed',note='added by the checker, who read it himself'): return dict(topic=topic,statement=statement,evidence=evidence,source=source,status=status,check=check,check_note=note)
RE_ST=[('In standing_bones_sophie.npz these pieces','In standing_bones_checked.npz these pieces'),('In standing_bones_sophie.npz the limbs','In standing_bones_checked.npz the limbs'),('The blades and ribs are NOT corrected there.','The check has also turned the blades 8 degrees inward, bent the lower ends of ribs D3 to D9 in and turned the hind feet 20 degrees outward.'),('see movement.json','see recommendation.joint_limits'),('are in movement.json','are in recommendation.joint_limits'),('(surface.json, ids edge_fingers_plate10 to _plate15 and edge_finger_width)','(measurements edge_fingers_plate10 to _plate15 and edge_finger_width)'),('Galton 2020 as quoted by a search result (not opened)','Galton 2020 (GA20), opened by the checker'),('lies 0.38 to 0.50 m ahead of the hips','lies 0.38 to 0.43 m ahead of the hips'),('get only 2 deg up','get only 1 deg up'),('recommended here (2.5 to 5 deg)','recommended here (1.5 to 4 deg)')]
def fresh(q):
    for f in('statement','evidence'):
        for a,b in RE_ST:
            if a in q.get(f,''):
                q[f]=q[f].replace(a,b)
                if q['check']=='confirmed': q['check'],q['check_note']='corrected','brought in line with the checked tables'
    return q
def statements():
    S=load('skeleton.json')['statements']; M=load('movement.json')['statements']; F=load('surface.json')['statements']; out=[]
    fixS={11:('18 plates were found with this animal. M15 (the describers) report a space above the front part of the tail and infer a lost plate, so 19; the mount fills it with a modelled plate 14. Galton 2020 (GA20 pp. 332-333) fills the gap with plate 15, which was found 2 m away, and counts 18. The type and the Denver skeleton have 17. Recommended here: 19, plate 14 as a separate part that can be left out.','both views written up, see conflicts'),
      12:('Plate 13 is the largest preserved plate (M15; GA20). In the type and in USNM 4714 it is plate 14. If plate 14 is put on, make it no larger than plate 13.','the older text made the lost plate 14 the largest'),
      17:('No shoulder spine has been found with Stegosaurus stenops and none belongs on the model. Bony grains of the throat are known in USNM 4934, 4936, 7615, 7947 and DMNH 2818, none with this animal. The "small keeled discs" once reported from DMNH 2818 were the section of a broken rib (GA20 p. 333).','source of the keeled discs cleared up'),
      30:('Hind: the bones with all three hoof bones cover about 210 x 240 mm; with horn, side cover and heel pad 330 x 297 mm. Fore: 195 x 290 mm.','sizes changed, see measurements FOOT_sole and HAND_sole'),
      34:('In the scan the lower ends of ribs D3 to D9 stick 2 to 21 cm out of the skin, because crushing straightened the ribs (B15). In standing_bones_checked.npz they are bent in: nothing sticks out.','bone file corrected')}
    for i,q in enumerate(S,1):
        q=copy.deepcopy(q); q['pack']='skeleton'
        if i in fixS: q['statement'],n=fixS[i]; q['check'],q['check_note']='corrected',n; q['source']+=' GA20' if i in(11,12,17) else ''
        else: q['check'],q['check_note']='confirmed','numbers in it read or measured again; wording is the researcher\'s'
        out.append(q)
    fixM={10:'final test: see recommendation.plates_and_motion.gaps_mm',11:'with the horn on the limits are 1, 2 and 4 deg per joint, see recommendation.joint_limits',13:'Carpenter 1998 now read: locked groups of vertebrae, most of the bend in the last third',15:'front pair on Cd35 (base x -2.41), rear pair on Cd39'}
    for i,q in enumerate(M,1):
        q=copy.deepcopy(q); q['pack']='movement'
        if i in fixM: q['check'],q['check_note']='corrected',fixM[i]; q['statement']=q['statement']+' [Checker: '+fixM[i]+'.]'
        elif i in(39,40): q['check'],q['check_note']='confirmed','Carpenter 1998 p. 142 read: standing on hind legs and tail "very improbable"'; q['source']+=' C98' if 'C98' not in q['source'] else ''
        else: q['check'],q['check_note']='confirmed','read again in the named source'
        toks=set(re.findall(r'\w+',q['source']))
        if toks and toks<=(ABS|NOT): q['check'],q['check_note']='not checkable','only the abstract could be opened'
        out.append(q)
    fixF={23:('Further back only single ones in the type: beside vertebrae 10, 11 and 16 and two at the rear foot of plate 10, probably moved there by water (GA20 p. 333). None lay between the left ribs and the plates; none on skull or body of DMNH 2818 (C98 p. 142).','"none anywhere else" was too strong; now with C98 and GA20'),
      30:('No horn sheath of a spike has been found: a claimed one from the JRDI 5ES quarry is most likely crushed bone. Healed breaks of the bone tips speak for a horn that stood less than 10 mm beyond the bone (McWhinney et al. 2001 in GA20 p. 362).','argument from Stegosaurus itself added')}
    for i,q in enumerate(F,1):
        q=copy.deepcopy(q); q['pack']='surface'; toks=set(re.findall(r'\w+',q['source']))
        if i in fixF: q['statement'],n=fixF[i]; q['check'],q['check_note']='corrected',n; q['source']+=' C98 GA20'
        elif toks<=(ABS|NOT): q['check'],q['check_note']='not checkable','only the abstract could be opened'
        elif toks&(ABS|NOT): q['check'],q['check_note']='confirmed','read again where the source is open; '+', '.join(sorted(toks&(ABS|NOT)))+': abstract only or not opened'
        else: q['check'],q['check_note']='confirmed','read again in the named source'
        out.append(q)
    out+=[st('small armour','Throat grains of the Denver skeleton: 4 to 27 mm across, about 5 mm apart, somewhat hexagonal, in rosettes, beside the skull but still a group. "At present, there is no evidence that the ossicles extended onto the skull or body as suggested by Gilmore (1914)."','read in the paper','C98 p. 142','measured'),
      st('plates','The plates sat in the skin, not in muscle; the skin of the back was very thick, up to 100 mm at the largest plates (height of the rough scars).','read in the paper','C98 p. 136','measured'),
      st('plates','The plates stood in two rows: in the type, in DMNH 2818 and in FHPR 572 rock lies between the bases of neighbouring, overlapping plates. This rules out a single row.','read in both papers','C98 p. 135 GA20 p. 359','measured'),
      st('plates','The largest plate leans to the right in the type, in DMNH 2818 (disputed) and in the mount of this animal, to the left in USNM 4714: both hands occur. M15: for this animal the side cannot be told from the bones.','read','GA20 p. 360 M15 p. 93','measured'),
      st('plates','Plate 13 stands wrongly turned in both mounts of this animal; the photograph on which the pack is built (longest side of the base down) lies within 9 to 12 degrees of the position that Siber and Moeckli and Galton give.','measured on Fig. 7B','GA20 p. 333','measured'),
      st('plates','The last four plates of this animal (16 to 19) are thin vertical plates without partners.','read','GA20 p. 344','measured'),
      st('tail','The rear face of the last hip vertebra looks upward and the first tail vertebra is wedge-shaped: the tail was held at about the level of the hips over its whole length.','read in the paper','C98 p. 138 GA20 p. 362','measured'),
      st('tail','The long plate bases tie groups of tail vertebrae together; the greatest bending lies in the last third. At the end of the swing the spikes could point a little more than square to the body.','read in the paper; Fig. 5B digitised','C98 pp. 139-142','measured'),
      st('spikes','The spikes point backward and sideways; the groove of the base lies along the vertebrae.','read in the paper','C98 pp. 138-141','measured'),
      st('spikes','Spikes of animals up to young adult age have thin walls and spongy bone; only old adults have thick walls. So the spikes of this young adult were perhaps more for show than for war.','Hayashi et al. 2012 as reported by GA20; the paper itself was opened only as an abstract','GA20 p. 363','measured'),
      st('rearing','Standing on the hind legs and the tail is "very improbable".','read in the paper','C98 p. 142','measured')]
    return walk([fresh(q) for q in out])
def conflicts():
    S=load('skeleton.json')['conflicts']; M=load('movement.json')['conflicts']; F=load('surface.json')['conflicts']; out=[]
    def add(what,a,b,use,why,check,note,pack): out.append(dict(what=what,a=a,b=b,use=use,why=why,check=check,check_note=note,pack=pack))
    US={1:('close pavement under the throat and behind the lower jaws (DMNH 2818), thinner on the sides of the neck (type), nothing on skull, back and flanks','C98 read: DMNH 2818 lay less disturbed than the type. That this animal had them is chosen: none were found with it'),
        3:('600 x 580 mm, if plate 14 is put on at all; never larger than plate 13','the plate itself is in dispute, see the conflict on the number of plates'),
        16:('blade turned 8 degrees inward about the shoulder joint, upper end at (1.144, +-0.302, 1.540)','then it lies on the ribs with 2 to 3 cm of muscle and 17 mm of cover'),
        18:('about 1,680 kg; range 1,560 to 2,120 kg','the sum of the published segments of this animal is 1,675.7 kg = 0.93 times the skin volume of this pack; the 1,560 kg of the main project may stay'),
        21:('330 x 297 mm (300-380 x 250-300)','bones with horn, side cover and heel pad; the tracks belong to other animals')}
    US[22]=('0.98 m over the ribs at x 0.95 and 1.05 m at x 0.66, both with skin; 1.32 m over the front corners of the hip blades','widths of the checked sections')
    UM={8:('sideways 139.5 deg in all, up 90, down 81','joint limits checked with plates and horn; the values of the model were set for stability'),19:('1.5 deg per joint to Cd5/6, 2 to Cd19/20, 4 behind = 139.5 deg','C98 Fig. 5B drawn with plates bends 85 deg, 63 of them in the last third; at 187 deg no plate touches, but the skin slides 3 to 4.5 cm under the ends of the long bases'),21:('5 mm outward (plates 1-4, 7, 8), 10 mm (5, 6 and 13-19), 0 (9-12)','smallest move that keeps all limits free with the horn on')}
    UM.update({11:('neck, trunk and tail of the model fit once the published parts are cut at the joints of the model (its first tail joint lies 0.58 m behind the hips); the head weighs 6 kg instead of 19, each fore limb 36 to 41 instead of 25; each hind limb 53 to 109 kg, depending on where the thigh ends','masses compared again with the same cuts, see recommendation.project_comparison'),
      15:('67 per cent standing (61 to 70), 62 to 71 in the walk; centre of mass 0.38 to 0.43 m ahead of the hip joints and 0.13 to 0.25 m below them','D25 read again: 0.381 and 0.428 m ahead, 0.134 and 0.178 m below; the sections of this file give 0.38 and 0.23'),
      16:('0.02 m outside the shoulder joint in the standing pose; up to 0.06 m if the plane of the bent arm turns 15 degrees outward, as it may in the walk (chosen, range 0.02 to 0.10)','the joint table has 0.021 m')})
    UF={11:('proportions of the scan: front rim of the eye socket 182 to 185 mm behind the beak tip (0.49 to 0.50 of 375 mm); all eye, brow, beak and nostril outlines as given','the photographs behind "0.59" are taken 30 to 40 deg from the front; the type skull is crushed (0.56 in a drawing)'),15:('close pavement of large grains (median 22 mm) under and behind the lower jaws; smaller ones (13 mm) on the sides of the neck','C98 p. 142 and Fig. 6 read and measured'),19:('1 C2, 2 C3, 3 C4, 4 C5, 5 C5, 6 C7, 7 C9, 8 C11, 9 D1, 10 D5, 11 D9, 12 D13, 13 Cd3, 14 Cd10, 15 Cd16, 16 Cd22, 17 Cd27, 18 Cd31, 19 Cd33','settled: the older list belonged to older places')}
    for i,c in enumerate(S,1):
        u=US.get(i); add(c['what'],c['a'],c['b'],u[0] if u else c['use'],u[1] if u else c.get('why',''),'corrected' if u else 'confirmed','decided anew by the checker' if u else 'both numbers seen; decision kept','skeleton')
    for i,c in enumerate(M,1):
        u=UM.get(i); add(c['topic'],c['one'],c['other'],u[0] if u else c['use'],u[1] if u else c.get('why',''),'corrected' if u else 'confirmed','decided anew by the checker' if u else 'both numbers seen; decision kept','movement')
    for i,c in enumerate(F,1):
        u=UF.get(i); add(c['topic'],c['a'],c['b'],u[0] if u else c['use'],u[1] if u else c.get('why',''),'corrected' if u else 'confirmed','decided anew by the checker' if u else 'both numbers seen; decision kept','surface')
    n='found by the checker'
    add('number of plates','19: a space above the front part of the tail suggested a lost plate (M15 p. 93); the finders say that a bulldozer may have destroyed one (Siber & Moeckli 2009 in GA20 p. 332)','18: plate 15, found 2 m away, fills the gap; the 18 found plates are the whole series (GA20 p. 333). The type and DMNH 2818 have 17','19, with plate 14 as a separate part','evidence does not settle it. With 19 the plates overlap a little in side view (spacing 0.96 of their mean length) as in the skeletons found in place (type 0.85 to 0.91); with 18 there are gaps (1.20). For 18 speaks that the sizes 13 : 15 fit 14 : 15 of the type. Variant with 18 plates: leave 14 out, set 11, 12, 13, 15 at x 0.65, 0.09, -0.54, -1.16 and change the side of 15 to 19','confirmed',n,'checker')
    add('horn beyond the bone of the spikes','less than 10 mm (McWhinney et al. 2001 in GA20 p. 362: bone tips broke and healed)','40 mm in the drawings of Gilmore and Lull; 105 to 132 mm by the law of the armoured dinosaur Borealopelta (90 mm in the surface part)','40 mm beyond the completed bone tip; range 5 to 130','the argument from Stegosaurus itself weighs more than the relative; 40 mm is the old middle way','corrected',n,'checker')
    add('length of the right thigh bone of the type USNM 4934','1,080 mm (G14 p. 83)','1,060 mm (B15 Table S4)','1,080','the first is the original measurement; the size factor to this animal changes by 2 per cent','confirmed',n,'checker')
    add('plate heights in Table 4 of M15','plate 11: 445, 12: 535, 13: 785 mm','photographs and scan, standing: 469, 487, 616 mm','photographs and scan','the table prints the greatest measure of the loose bone; greatest slanting measure of plate 13 is 749 mm on the photograph','confirmed',n,'checker')
    add('how far the tail bends sideways','85 deg (drawing with plates, C98 Fig. 5B); 85 to 90 deg (mount)','187.5 deg (movement part); 180 deg for the relative Kentrosaurus','139.5 deg as the limit, 85 to 100 deg for a strike picture','between the two; plates and horn stay free','corrected',n,'checker')
    add('depth of the plates in the skin','lowest fifth (M15, plate 13); up to 100 mm (C98 p. 136)','basal third (Buffrenil et al. 1986 in GA20 p. 354)','one third on the small neck plates (31-36 mm), 80 to 111 mm on the large ones','fits both the scars and the length of the plates','confirmed',n,'checker')
    add('size of the throat grains','median 22 mm, 1,665 per m2, 60 per cent covered (DMNH 2818, C98 Fig. 6)','median 13.4 mm, 3,200 per m2, 46 per cent (type, G14 pl. 22)','first for the throat, second for the sides of the neck','different places of the body and different animals','confirmed',n,'checker')
    for q in out:
        for f in('a','b'): q[f]=q[f].replace('recommended sum 187 deg','first version of this pack 187 deg') if isinstance(q[f],str) else q[f]
    return walk(out)
def sources():
    S=load('skeleton.json')['sources']; M=load('movement.json')['sources']; F=load('surface.json')['sources']; o={}
    for L in (S,M,F):
        for q in L:
            q=copy.deepcopy(q); k=KEY.get(q['id'],q['id']); q['id']=k
            if k in o:
                for f in q:
                    if not o[k].get(f) and q[f]: o[k][f]=q[f]
            else: o[k]=q
    for q in o.values():
        q['check']='confirmed' if q['opened'] in('full text','figures only') else 'not checkable'
        q['check_note']={'full text':'local copy opened by the checker','figures only':'figures looked at','abstract only':'only the abstract is known','not opened':'known only through others'}.get(q['opened'],'')
    o['C98']=dict(id='C98',citation='Carpenter K. 1998. Armor of Stegosaurus stenops, and the taphonomic history of a new specimen from Garden Park, Colorado. Modern Geology 23: 127-144',doi='',url_opened='https://www.canoncity.gov/DocumentCenter/View/3194',opened='full text',local_path=B+'papers/check_carpenter1998/carpenter1998a.pdf',license='"Copyright 2001, All Rights Reserved"; private reference only',check='confirmed',check_note='found and read by the checker; the three researchers could not reach it')
    o['GA20']=dict(id='GA20',citation='Galton P.M. 2020. Dermal armor of plated ornithischian dinosaur Stegosaurus from Morrison Formation (Upper Jurassic) of Colorado and Wyoming (based mostly on bones collected in 1877-1889 for O. C. Marsh), and Utah. Revue de Paleobiologie 39(2): 311-370',doi='10.5281/zenodo.4460690',url_opened='https://zenodo.org/api/records/4460690/files/311-370_Galton.pdf/content',opened='full text',local_path=B+'papers/check_galton2020/galton2020.pdf',license='CC BY 4.0 (record page)',check='confirmed',check_note='found and read by the checker; not known to the three researchers')
    return walk(list(o.values()),skip=('id','path','local_path','url_opened','doi','citation'))
OLD={'compare_project_model_against_evidence.png':'first version of the evidence; see figures/chk_model_against_evidence.png','computed_tail_limit_left_top.png':'older limit of 187 deg; now 139.5, see figures/chk_control_limits.png','computed_pose_tail_strike_left.png':'older limits (131 deg); now 98 deg','computed_pose_tail_strike_top.png':'older limits (131 deg); now 98 deg','computed_pose_head_high.png':'older: 1 and 3 deg per joint; now 1, 2 and 3','computed_rearing_45deg_not_recommended.png':'hypothesis only; Carpenter 1998 calls it very improbable','plan_feet_and_hooves_NHMUK_R36730.png':'shape of the hooves still right; the hind sole is now 330 x 297 mm, see figures/chk_feet_final.png','plan_spike_horn_outlines_NHMUK_R36730.png':'horn drawn 90 mm long; now 40 mm','computed_skin_over_bones_three_views.png':'before the correction of shoulder, hips and feet; see figures/chk_control_side.png','recommended_animal_side_top_front.png':'before the correction; see figures/chk_control_side.png','recommended_body_sections_over_bones.png':'before the correction','computed_skin_sections_over_bones.png':'before the correction','overlay_recommended_face_on_scan_NHMUK_R36730.png':''}
def figures():
    out=[]; seen=set()
    for n in ('skeleton.json','movement.json','surface.json'):
        for q in load(n)['figures']:
            q=copy.deepcopy(q); b=os.path.basename(q['path']); 
            if b in seen: continue
            seen.add(b); q['path']=B+'figures/'+b if os.path.exists(B+'figures/'+b) else q['path']; ok=os.path.exists(q['path'])
            q['check']='corrected' if OLD.get(b) else ('confirmed' if ok else 'not checkable'); q['check_note']=OLD.get(b) or ('looked at' if ok else 'file not found'); out.append(q)
    new=[('checked_animal_three_views.png','the recommended animal with plates and spikes from the side, from above and from the front over the real bones, with a scale bar; drawn from evidence.json alone','START HERE: the picture for everybody'),('chk_model_against_evidence.png','the training model of the main project and the recommended animal, outlines over each other, side and top','what to change in the training model'),('chk_control_side.png','side view drawn from evidence.json alone over the bones of the scan in the recommended pose','first picture to look at: body, plates, spikes, joints'),('chk_control_top.png','the same from above','width of hips, ribs, neck, tail; places of plates and spikes; tracks of the feet'),('chk_control_front.png','the same from the front','width, lean of the plates, stand of the legs'),('chk_control_limits.png','tail at its limits and in the strike, neck at its limits, drawn from evidence.json alone','joint limits'),('chk_feet_final.png','soles and hooves of the left feet over the foot and hand bones, seen from above','feet'),('chk_throat_ossicles_DMNH2818.png','throat grains of the Denver skeleton with the outlines cut by the checker (Carpenter 1998 Fig. 6)','size, spacing and pattern of the throat armour'),('chk_tail_bend_carpenter1998.png','Carpenter 1998 Fig. 5: tail bent with and without plates, spikes from above and behind','direction of the spikes, shape of the tail curve'),('chk_plates_galton2020_fig7.png','all 18 plates of this animal in left side view, front to the left, with the quarry map (Galton 2020 Fig. 7, CC BY)','which way round the plates stand; where they were found')]
    for a,b,c in new: out.append(dict(path=B+'figures/'+a,shows=b,use=c,check='confirmed',check_note='made or chosen by the checker'))
    return walk(out)
def not_found():
    S=load('skeleton.json')['not_found']; M=load('movement.json')['not_found']; F=load('surface.json')['not_found']; out=[]
    for n,L in (('skeleton',S),('movement',M),('surface',F)):
        for q in L:
            t=json.dumps(q)
            if 'arpenter' in t and '1998' in t and 'Galton' not in t: continue
            out.append(dict(q,pack=n) if isinstance(q,dict) else dict(what=q,pack=n))
    for a,b in (('Siber H.J. & Moeckli U. 2009, The Stegosaurs of the Sauriermuseum Aathal','the finders\' own pictures of the plates; reproduced in part in Galton 2020 Fig. 7'),('McWhinney L. et al. 2001, Posttraumatic chronic osteomyelitis in Stegosaurus dermal spikes (in The Armored Dinosaurs)','healed spike tips, length of the horn; known through Galton 2020 and Mallison 2011'),('Carpenter K. et al. 2005, Evidence for predator-prey relationships ... Allosaurus and Stegosaurus (in The Carnivorous Dinosaurs)','force and speed of the tail; only a dead museum link'),('Hayashi S. et al. 2009, Palaeontology / J. Vertebrate Paleontology on the growth of the plates','the page asks for a bot check: not opened'),('Cameron R.P. et al. 2015, 2016 on the handedness of Stegosaurus','known through Galton 2020 p. 360'),('Buffrenil V. de et al. 1986, Growth and function of Stegosaurus plates. Paleobiology 12: 459-473','fibres in the basal third of the plates; known through Galton 2020 p. 354')): out.append(dict(what=a,why=b,pack='checker'))
    return walk(out)
if __name__=='__main__':
    import collections
    for f in (statements,conflicts,sources,figures,not_found):
        o=f(); print(f.__name__,len(o),collections.Counter(q.get('check') for q in o))
    print([ (q['path'][-50:],q['check']) for q in figures() if q['check']!='confirmed']); print([(q['what'] if isinstance(q['what'],str) else '')[:140] for q in not_found()])
    print([ (q['id'],q['opened']) for q in sources() if q['opened']!='full text'])
