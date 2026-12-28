# Part 02: bone by bone comparison, scans, statements read so far, conflicts
import json
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'; P=B+'papers/'
S=[];M=[];T=[];C=[];N=[];F=[]
def src(id,cit,doi,url,opened,path,lic): S.append(dict(id=id,citation=cit,doi=doi,url_opened=url,opened=opened,local_path=path,license=lic))
def m(id,what,value,unit,spec,source,where,status,how='',note=''): M.append(dict(id=id,what=what,value=value,unit=unit,specimen=spec,source=source,where=where,status=status,how=how,note=note))
def st(topic,statement,evidence,source,status): T.append(dict(topic=topic,statement=statement,evidence=evidence,source=source,status=status))
src('si_v8335','Smithsonian Digitization Program Office. 3D scan of right maxilla USNM V8335, Allosaurus fragilis, Felch Quarry 1 (3d_package:1a090f67-0f38-438b-b0ac-da2f5ab434ba)','','https://3d-api.si.edu/content/document/3d_package:1a090f67-0f38-438b-b0ac-da2f5ab434ba/ (GLB, 150k faces)','full text',P+'si_maxilla_v8335/max150k_std.glb','scene file says "(c) Smithsonian Institution. All rights reserved"; terms page not readable by script. Used only to take measurements, nothing redistributed')
src('si_v2315','Smithsonian Digitization Program Office. 3D scan of left dentary USNM V2315, holotype of Labrosaurus ferox Marsh 1884 (3d_package:4ed91b2b-45ca-4baf-b4fc-bd18fd9741cb)','','https://3d-api.si.edu/content/document/3d_package:4ed91b2b-45ca-4baf-b4fc-bd18fd9741cb/','full text',P+'si_labrosaurus/lab150k_high.glb','as si_v8335')
U='USNM 4734'; g='gilmore1920'; D='DINO 2560 (= UUVP 6000)'; cl='chure_loewen2020'; ma='madsen1976'
# --- comparison of single bones
cmpn=[('maxilla, tooth row',292,'357-358','323 (Plate 1); 300-312 (Plate 6)','0.82','0.90 to 0.97'),
('maxilla, greatest length with the inner process',360,'not given','405','','0.89'),
('premaxilla, tooth edge to nostril edge',83,'104 and 112 (table 1; one of the two depths is a printing error for the other or a real difference left/right)','97','0.74 to 0.80','0.86'),
('premaxilla, front to back',105,'about 125 (drawing, projected)','120','0.84','0.875'),
('nasal, length',360,'not given; 455 in the average animal','455','','0.79'),
('lacrimal, length',194,'220 (drawing)','218','0.88','0.89'),
('lacrimal, height (left bone, Fig. 8, scaled by the 194 mm)',211,'254 (drawing)','236','0.83','0.89'),
('postorbital, height',190,'184 (drawing)','201','1.03','0.95'),
('postorbital, length',160,'about 199 (drawing, with the inner part seen from the side)','166','','0.96'),
('jugal, length',295,'about 330 (drawing)','340','0.89','0.87'),
('jugal, height',144,'not given','182','','0.79'),
('quadratojugal, height',135,'not given','144','','0.94'),
('quadrate, height',192,'187 (drawing)','205 (199 to 211)','1.03','0.94'),
('quadrate, width of the lower joint',89,'not given','93','','0.96'),
('parietal crest to lower end of quadrate',355,'374 (drawing)','not given','0.95',''),
('crest top to lower end of quadrate (as assembled)',353,'412 (drawing)','not given','0.86','')]
for i,(w,u,d,a,r,q) in enumerate(cmpn):
    m(f'cmp_{i:02d}',f'{w}: USNM 4734 against DINO 2560 and the Cleveland-Lloyd average animal "No. 33"',f'{u} ; DINO 2560 {d} ; No. 33 {a}','mm','USNM 4734 ; DINO 2560 ; UUVP composite No. 33',f'{g}+{ma}+{cl}','Gilmore text p. 15 to 24; Madsen tables 1 and 2 and Plates 1, 3 to 6 on their scale bars; Chure and Loewen Fig. 16A on its scale bar','measured','ratios computed by me','ratio to DINO 2560 '+(r or '-')+'; ratio to No. 33 '+(q or '-'))
m('row_drop_gilmore','tooth row above the jaw joint, as assembled in Plate 4 fig. 2',23,'mm',U,g,'Plate 4 fig. 2','measured','0.580 mm per pixel from premaxilla-quadrate 640 mm','assembly wrong, do not use')
m('row_drop_d2560','tooth row above the jaw joint (middle of the maxillary row)',91,'mm',D,cl,'Fig. 16A','measured','scale bar 253 px = 100 mm','0.110 of premaxilla-quadrate length')
m('nasal_pitch','slope of the nasals against the tooth row: assembled skull of Gilmore / DINO 2560','32 / 13.6','degree','USNM 4734 (plaster assembly) / DINO 2560',f'{g}+{cl}','Plate 4 fig. 2 / Fig. 16A','measured','angle on the figure')
# --- scan of V8335
s='si_v8335'; V='USNM V8335 (right maxilla, same quarry as USNM 4734)'
for a in [('v8335_len','greatest length with inner front process, rear tip broken off',354),('v8335_outer','outer face, front to rear',341),('v8335_h','height with the ascending process',238),('v8335_t','greatest thickness',63),('v8335_row','tooth row, at least 16 sockets, about',313),('v8335_fen','tooth edge at the sixth tooth to the lower rim of the maxillary opening',81)]:
    m(a[0],'maxilla: '+a[1],a[2],'mm',V,s,'3D scan','measured','coordinates on the scan (metres, true scale)')
m('v8335_crown10','tenth maxillary tooth, complete: crown out of the bone / base length','40 / 21','mm',V,s,'3D scan','measured')
m('v8335_foramina','height of the lower row of nerve openings above the tooth edge','8 to 14','mm',V,s,'3D scan','measured')
L_='USNM V2315 (left dentary, type of "Labrosaurus ferox", Felch Quarry 1)'; l_=s.replace('8335','2315')
m('v2315_len','left dentary: greatest length, front tip to end of the rear process / length along the tooth edge','434 / 417','mm',L_,l_,'3D scan, turned level with its tooth edge (scripts/head_lab_measure.py, head_lab_depth.py)','measured','','front 63 mm deformed by an injury and without teeth: do not copy its outline')
m('v2315_depth','left dentary: depth square to the tooth edge at 80 / 110 / 140 / 155 / 170 / 200 / 230 / 260 mm behind the tip','66 / 68 / 67 / 64 / 64 / 68 / 76 / 85','mm',L_,l_,'3D scan','measured','','even depth along the tooth row, no waist; crusts on the tooth edge add 1 to 3 mm; the same in USNM 8335: "remains about the same depth (65 mm.) until toward the posterior end of the dental series" (Gilmore 1920 p. 25)')
m('v2315_thick','left dentary: thickness, 65 to 305 mm behind the tip','31 to 35','mm',L_,l_,'3D scan','measured')
m('v2315_teeth','left dentary: teeth in place / first one behind the tip / last one behind the tip','12 / 63 / about 265','mm',L_,'gilmore1920+si_v2315','text p. 125 (Hay); last one read on the scan from above','measured','','spacing about 18 mm; with the lost front teeth a normal row of 15 to 16')
m('v2315_tooth_base','left dentary: base length x width of the first tooth kept / of the new tooth at the sixth place','15 x 9 / 8.5 x 5.5','mm',L_,'gilmore1920','text p. 125 (Hay)','measured')
m('v2315_notch','left dentary: notch of the old injury: from / to behind the tip, lowest place, how deep below the tooth edge / below the front corner','15 / 60, 35, 25 / 11','mm',L_,l_,'3D scan','measured','','smooth, healed bone')
# --- statements
st('skull length','The face of USNM 4734 looks short for two reasons: the front bones are really somewhat small against the back of the skull (tooth row 0.82, premaxilla 0.74 to 0.80 but quadrate and postorbital 1.0 of DINO 2560), and the assembly of about 1915 pushed them together (nasals pitched 32 degrees instead of about 14).','bone by bone comparison cmp_00 to cmp_15; Madsen 1976 p. 14: "the inaccurate plaster restoration of the left premaxilla and the right maxilla, which repair effectively foreshortened and thereby gave the specimen a significantly distorted lateral and dorsal configuration"; Gilmore 1920 himself: "because of distortion by crushing, it was necessary to compromise in regard to the exact articulation"','gilmore1920+madsen1976+chure_loewen2020','measured')
st('skull length','Laid together again in side view at the sizes of Gilmore\'s text, the real bones of USNM 4734 give 677 mm from the front of the premaxilla to the back of the quadrate (Gilmore: 640).','figures/skull_lateral_USNM4734_rearticulated_bones.png (own work)','gilmore1920','estimated')
st('real and plaster','Missing in USNM 4734 and plaster in every old picture of it: left premaxilla, right maxilla, right prefrontal, left jugal, quadrate and quadratojugal, left pterygoid, palate in front of the ectopterygoids, the whole front half of the lower jaw (the dentary shown is USNM 8335, another animal), foot of the right lacrimal.','Gilmore 1920 text p. 8 to 27, Plate 4 (hatched = plaster), Smithsonian photo 10810005 (plaster is white)','gilmore1920+nmnh_photos','measured')
st('species marks','A. fragilis has no pinched crest on the nasals in front of the lacrimal horn (that is A. jimmadseni, up to 22 mm high) but a thickened, blocky edge that overhangs the antorbital fossa sideways.','Chure and Loewen 2020, differential diagnosis and nasal description','chure_loewen2020','measured')
st('species marks','The lacrimal horns of A. fragilis are lower than those of A. jimmadseni; lower edge of the jugal strongly S-shaped; rear end of the maxilla bent down; skull wider behind; tooth row higher above the jaw joint.','Chure and Loewen 2020','chure_loewen2020','measured')
st('boss behind the eye','There is NO boss behind the eye: the upper front corner of the postorbital is thickened and rough but "does not form a postorbital boss".','Chure and Loewen 2020, postorbital','chure_loewen2020','measured')
st('eye','Sclerotic ring kept in the upper part of the orbit in DINO 11541 (at least 8 plates, about one quarter of the ring) and MOR 693. "The eye was subequal in size to the maxillary fenestra" and "would occupy only the dorsalmost part of the orbit".','Chure and Loewen 2020 p. 25 and Figs 4, 5 (A. jimmadseni)','chure_loewen2020','measured')
st('eye','Madsen thought the eye twice as large as that of a Tyrannosaurus of the same size: speculation, contradicted by the sclerotic rings.','Madsen 1976','madsen1976','measured')
st('bite','Upper teeth stand outside the dentary and hide its upper edge and its teeth when the mouth is shut; the lower jaw is shorter than the upper (overbite); tips of the dentary teeth reach the lower edge of the inner plates of the upper row; there are no pits for the lower teeth.','Chure and Loewen 2020 (left sides of DINO 11541 and MOR 693 are preserved shut)','chure_loewen2020','measured')
st('teeth','Five teeth in every premaxilla; 14 to 17 sockets in the maxilla (25 of 37 bones have 16); 14 to 17 in the dentary (27 of 44 have 16, 14 have 17).','Madsen 1976 p. 21 and 28 (counts on Cleveland-Lloyd bones)','madsen1976','measured')
st('teeth','Premaxillary teeth D-shaped in section; maxillary teeth flatter and more curved toward the back and smaller in the rear third. Denticles about 10 per 5 mm on both edges; the front edge has none near the base.','Madsen 1976; Gilmore 1920 p. 30','madsen1976+gilmore1920','measured')
st('teeth','Maxillary teeth stand upright in front and lean back more and more toward the rear; the longest stand in the middle of the front half (3rd to 6th).','Chure and Loewen 2020; Fig. 4','chure_loewen2020','measured')
st('nerve openings','Premaxilla: one irregular row of openings 10 mm above the tooth edge and parallel to it. Maxilla: a lower row parallel to the edge and an upper curved row rising forward to a third of the height of the bone. Dentary: at least one row parallel to the tooth row, about one tooth width below its edge; round in front, flat ovals behind.','Madsen 1976 p. 17; Gilmore 1920 p. 21; Chure and Loewen 2020','madsen1976+gilmore1920+chure_loewen2020','measured')
st('horn cover','Rough bone runs without a break from the postorbital over the lacrimal to the nasal edge; Gilmore calls the sharp raised rough outer edge of the nasals "suggestive of a chitinous covering". Lacrimal walls are thin, the horn is hollow; Madsen thinks it was a brow or sunshade, not a weapon.','Gilmore 1920 p. 18; Madsen 1976','gilmore1920+madsen1976','measured')
st('nostril','Long axis of the bony nostril rises backward by about 20 degrees; the maxilla has no share in its rim.','Chure and Loewen 2020','chure_loewen2020','measured')
st('cheek','The jugal takes part in the rim of the antorbital opening and overlaps the lacrimal from outside; the rim of the antorbital fossa runs without a break over jugal and lacrimal. Madsen\'s composite is wrong there.','Evers et al. 2020','evers2020','measured')
st('lower jaw','Outer opening of the lower jaw is LONG and shallow in DINO 2560 (both sides); the angular reaches the rear end of the jaw. Madsen drew it too small.','Chure and Loewen 2020 Fig. 16','chure_loewen2020','measured')
st('lower jaw','Front ends of the two jaws were joined by ligament only; dentary laps loosely over the bones behind it (limited play), the splenial is no hinge as in Deinonychus; a process behind the joint keeps the jaw from slipping back.','Madsen 1976 p. 28 to 33; Chure and Loewen 2020','madsen1976+chure_loewen2020','measured')
st('tongue bones','Hyoid rods are kept in DINO 11541, MOR 693 and, per Carrano, Loewen and Evers 2018 as cited there, in USNM 4734: two curved rods, front ends about 20 mm apart, just behind and below the last dentary tooth.','Chure and Loewen 2020 Figs 8 and 13','chure_loewen2020','measured')
# --- conflicts
def c(what,a,b,use,why): C.append(dict(what=what,one=a,other=b,use=use,why=why))
c('skull length of USNM 4734','640 mm premaxilla to quadrate, 605 mm to condyle (Gilmore 1920, assembled)','677 mm from the same bones laid together again (this work)','677 (range 650 to 700)','plaster premaxilla and maxilla, nasals pitched 32 degrees; Madsen 1976 p. 14 says the same')
c('height of the lacrimal of USNM 4734','254 mm (Gilmore text, right bone)','about 211 mm (left bone in Fig. 8, scaled by the 194 mm length)','211','the foot of the right bone is plaster (Smithsonian photo 10810005)')
c('figure scales in Gilmore 1920','printed captions: Figs 4 to 6 and 13 "1/4", 7 "1/2", 8 to 12 "1/3"','lengths in the text need Fig. 8 about 1/4, Fig. 10 about 1/2.7, Fig. 13 about 1/4.5; Figs 9 and 12 agree with 1/3','each figure scaled by a length from the text','printed fractions are unreliable')
c('jugal of USNM 4734','295 mm (text)','273 mm (Fig. 13 scaled by the quadrate)','295 in the table, 273 projected in side view','the bone is bent, a side view shows less')
c('does the maxilla touch the nostril rim','yes (Osborn 1912, Madsen 1976)','no (Chure and Loewen 2020)','no','newer study of articulated skulls')
c('does the jugal touch the antorbital opening','no (Madsen 1976 Plate 1)','yes (Osborn, Gilmore, Evers et al. 2020)','yes','seen in every articulated skull by Evers et al.')
c('outer opening of the lower jaw','small (Gilmore, Madsen composite)','long and shallow (DINO 2560, both sides)','long and shallow','articulated jaw')
c('size of the eye','very large (Madsen 1976)','about the size of the maxillary opening (Chure and Loewen 2020)','small','sclerotic rings')
c('height of the tooth row above the jaw joint','23 mm (Gilmore Plate 4), 25 to 38 mm (Madsen composite)','91 mm (DINO 2560)','74 to 84 mm for USNM 4734','DINO 2560 is one real articulated skull, the others are assembled')
c('depth of the premaxilla of DINO 2560','104 to 112 mm (Madsen table 1)','122 mm (Chure and Loewen Fig. 16A, vertical, with the slope of the bone)','table','drawing is a projection of the whole bone')
c('length of the stapes','about 100 mm, a guess (Madsen 1976)','at least 63 mm preserved (DINO 11541)','63 or more','measured bone')
N+=['Carrano M.T., Loewen M.A., Evers S.W. 2018, Bull. Zool. Nomenclature 75: 59-64 (list of the bones of USNM 4734 with hyoids): bioone.org and biotaxa.org not readable; only cited through Chure and Loewen 2020']
F.append(dict(path=B+'figures/skull_lateral_USNM4734_rearticulated_bones.png',shows='real bones of USNM 4734 (Gilmore Figs 8B, 9A, 10A, 12 and rear half of Plate 4 fig. 2), each scaled by a length in his text, laid together; thin grey line = outline of DINO 2560 x 0.82; axis in mm from the jaw joint',use='length and height of the honest skull'))
json.dump(dict(frame='head frame: mm, x forward along the upper tooth row, y to the animal\'s left, z up; x = 0 and z = 0 at the center of the jaw joint (quadrate condyle on the articular). The tooth row is horizontal',measurements=M,statements=T,sources=S,conflicts=C,not_found=N,figures=F),open(B+'scripts/head_parts/02_compare.json','w'),indent=1,ensure_ascii=False)
