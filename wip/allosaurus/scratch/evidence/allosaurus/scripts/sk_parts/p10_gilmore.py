# tables of Gilmore 1920 (USNM Bulletin 110), every number read by eye on the 350 dpi page image
G='gilmore1920'; M=[]
def m(id,what,v,unit,spec,where,how='read on the page image',note=None,status='measured',src=G):
    d=dict(id=id,what=what,value=v,unit=unit,specimen=spec,source=src,where=where,status=status,how=how)
    if note: d['note']=note
    M.append(d)
A='USNM 4734'; B='USNM 8367'; C='USNM 8423'; D='USNM 8405'; E_='USNM 2323'
# ---- vertebrae in front of the sacrum: greatest centrum length, width of the rear end, total height, least width; order 4734, 8367; e = Gilmore's estimate
N=None
pres={ # name:(L4734,L8367,W4734,W8367,H4734,H8367,least4734,least8367)
'C1':(28,N,60,N,N,N,N,N),'C2':(85,89,53,66,170,215,24,31),'C3':(105,105,60,77,187,225,36,51),'C4':(102,106,75,85,192,235,42,60),
'C5':(109,111,76,94,188,247,46,61),'C6':(111,121,83,104,N,248,44,65),'C7':(115,125,95,105,195,276,49,65),'C8':(115,120,94,117,N,N,52,66),
'C9':(123,122,92,110,210,N,50,64),'B1':(N,)*8,'B2':(88,N,N,N,N,N,N,N),'B3':(77,89,86,108,N,253,44,59),'B4':(74,78,75,103,N,255,29,52),
'B5':(72,N,80,N,N,N,21,N),'B6':(74,85,82,100,N,283,22,45),'B7':(81,80,83,N,N,310,23,41),'B8':(81,88,N,110,N,332,N,43),'B9':(N,87,96,110,290,333,N,43),
'B10':(85,94,107,115,315,350,30,46),'B11':(94,96,114,129,332,365,39,50),'B12':(93,99,120,135,N,375,38,58),'B13':(99,N,127,N,330,N,41,N),'B14':(106,102,N,142,N,405,45,60)}
for sp,k in((A,0),(B,1)):
    m('presacral_centrum_length_'+sp.split()[1],'greatest length of each centrum in front of the sacrum, C1-C9 neck (C1 atlas), B1-B14 back; null = not given',{n:v[k] for n,v in pres.items()},'mm',sp,'table p. 43 (PDF p. 61)',note='GREATEST length: in the neck the front ball (about 10 mm) sits inside the vertebra ahead, so the joint spacing is shorter, see spine_lengths' if k==0 else 'its centra are about as long as those of USNM 4734 but 1.15 to 1.3 times as wide: a stouter animal')
    m('presacral_rear_width_'+sp.split()[1],'width of the rear end of each centrum',{n:v[2+k] for n,v in pres.items() if v[2+k]},'mm',sp,'table p. 43')
    m('presacral_total_height_'+sp.split()[1],'height of each vertebra from the underside of the centrum to the tip of the spine',{n:v[4+k] for n,v in pres.items() if v[4+k]},'mm',sp,'table p. 43',note='C5 188 is marked as an estimate by Gilmore' if k==0 else None)
    m('presacral_least_width_'+sp.split()[1],'least width of each centrum (waist)',{n:v[6+k] for n,v in pres.items() if v[6+k]},'mm',sp,'table p. 43')
m('sacral_centrum_length_4734','length of each hip vertebra S1-S5',{'S1':116,'S2':104,'S3':104,'S4':108,'S5':104,'sum_printed':536},'mm',A,'table p. 45 (PDF p. 63)',note='width of the rear end of S5: 108 mm')
m('sacral_centrum_length_8423','length of each hip vertebra S1-S5',{'S1':90,'S2':99,'S3':104,'S4':120,'S5':114,'total_printed':540},'mm',C,'table p. 45',note='S1 estimated by Gilmore; width of S5 117')
m('sacral_centrum_length_8405','length of each hip vertebra S1-S5',{'S1':120,'S2':96,'S3':107,'S4':125,'S5':118,'total_printed':575},'mm',D,'table p. 45',note='width of S5 125; span over the side processes of S1 190')
m('sacral_centrum_length_8367','length of the last two hip vertebrae',{'S4':152,'S5':132},'mm',B,'table p. 45',note='width of S5 146')
m('caudal_centrum_length_8367','length of the first seven tail vertebrae',{'Ca1':121,'Ca2':123,'Ca3':125,'Ca4':120,'Ca5':118,'Ca6':120,'Ca7':120},'mm',B,'table p. 46 (PDF p. 64)')
m('caudal_front_width_8367','width of the front end of the first seven tail vertebrae',{'Ca1':133,'Ca2':133,'Ca3':123,'Ca4':113,'Ca5':115,'Ca6':112,'Ca7':95},'mm',B,'table p. 46')
m('caudal_front_height_8367','height of the front end of the first seven tail vertebrae',{'Ca1':138,'Ca2':140,'Ca3':130,'Ca4':126,'Ca5':115,'Ca6':115,'Ca7':97},'mm',B,'table p. 46')
m('chevron_longest_8367','longest chevron (probably the fourth): length, width of the upper end',{'length':252,'width_top':79},'mm',B,'text p. 48',note='first chevron hangs between tail vertebrae 1 and 2')
m('tail_count_4734','number of tail vertebrae',{'found':33,'estimate_of_Gilmore_for_the_whole_tail':'at least 45'},'count',A,'text p. 45',note='the tail was joined and nearly complete when found; 33 vertebrae were picked out of the quarry dump, so their order is lost')
m('neck_rib_C3_4734','length of the complete rib of neck vertebra 3',268,'mm',A,'text pp. 48-49',note='reaches back to the rear border of C5; its last quarter bends down')
m('back_rib_count','back ribs on each side',14,'count',A,'text p. 50 and 53',note='first nearly straight down, the middle ones barrel-shaped, the longest probably the 6th; no rib length printed because the ends are missing; the last one lies under the front of the hip blade')
m('belly_ribs_4734','belly ribs found in order on one side',14,'count (at least)',A,'text p. 53-55 and plate 15',note='short outer rods 80 to 110 mm long')
# ---- shoulder and arm
m('scapulocoracoid_4734','shoulder blade with coracoid, right side: length of both along the outer curve',795,'mm',A,'table p. 58',note='firmly fused; the left blade is broken and healed crooked (plate 5)')
m('scapula_4734','shoulder blade alone, right: length; greatest breadth (lower end); breadth of the upper end (e); least breadth; opening of the shoulder socket; thickness above the socket',{'length':652,'greatest_breadth':175,'upper_end_breadth':145,'least_breadth':52,'socket_opening':71,'thickness_above_socket':58},'mm',A,'table p. 58')
m('coracoid_4734','coracoid, right: fore-aft width and depth',{'fore_aft':120,'depth':170},'mm',A,'table p. 58')
m('humerus_4734','upper arm bone, right: length; width of upper and lower end; least shaft diameter',{'length':310,'upper_end':118,'lower_end':100,'least_shaft':38},'mm',A,'table p. 59',note='upper and lower end are twisted 50 degrees against each other (text)')
m('ulna_4734','ulna, right: length; upper end; lower end; least shaft',{'length':263,'upper_end':90,'lower_end':55,'least_shaft':24},'mm',A,'table p. 60')
m('radius_4734','radius, right: length; upper end; lower end; least shaft',{'length':222,'upper_end':56,'lower_end':40,'least_shaft':20},'mm',A,'table p. 60')
m('metacarpals_4734','hand bones (right / left): length',{'I':[73,None],'II':[125,122],'III':[105,97]},'mm',A,'table p. 63 (PDF p. 81)')
m('metacarpals_width_4734','hand bones: width of the upper end, lower end, shaft (right)',{'I':[35,36,35],'II':[56,46,22],'III':[29,23,11]},'mm',A,'table p. 63')
m('finger_bones_4734','finger bones (right / left), length; the last of each row is the claw core, straight line',{'I':[[136,138],[118,120]],'II':[[94,94],[102,None],[95,None]],'III':[[50,42],[41,43],[52,55],[61,59]]},'mm',A,'table p. 63')
# ---- hip
m('ilium_4734','hip blade: length and height',{'left_length':672,'left_height_above_middle_of_socket':283,'left_height_above_front_stalk':392,'left_socket_length':180,'front_stalk_length':177,'rear_stalk_length':78,'right_length_as_restored':720,'right_height':335,'right_socket_length':222},'mm',A,'table p. 66',note='only the LEFT blade has its true front end; the front of the right one was wrongly restored')
m('pubis_4734','pubis, both sides: length; boot length; boot width over both; upper end; both shafts together at the middle; opening between the shafts',{'length':680,'boot_length':370,'boot_width_both':185,'upper_end':210,'shafts_width_both':165,'opening_length':120},'mm',A,'table p. 67')
m('pubis_8367','pubis: length; boot length; boot width over both; upper end; shafts together',{'length':740,'boot_length':465,'boot_width_both':240,'upper_end':280,'shafts_width_both':180},'mm',B,'table p. 67',note='the opening of the pelvis between the pubes is only 140 mm wide (text)')
m('ischium_4734','ischium: length; upper end; lower end; least shaft',{'length':575,'upper_end':260,'lower_end_at_least':115,'least_shaft':35},'mm',A,'table p. 68')
m('ischium_8367','ischium: length; upper end (e); lower end; least shaft',{'length':650,'upper_end':225,'lower_end':135,'least_shaft':38},'mm',B,'table p. 68')
# ---- leg
m('femur_4734_printed','thigh bone as printed: length; width of head end; width over the lower condyles; shaft at the middle',{'length':850,'head_end':195,'condyles':182,'mid_shaft':95},'mm',A,'table p. 69',note='THE LENGTH IS WRONG, see conflicts; use 770')
m('femur_8423','thigh bone: length; head end; condyles; mid-shaft',{'length':805,'head_end':190,'condyles':180,'mid_shaft':75},'mm',C,'table p. 69')
m('femur_2323','thigh bone: length; head end; condyles; mid-shaft',{'length':645,'head_end':160,'condyles':145,'mid_shaft':72},'mm',E_,'table p. 69')
m('tibia_4734','shin bone without the ankle bones: length; upper end; lower end',{'length':690,'upper_end':210,'lower_end':185},'mm',A,'table p. 71')
m('fibula_4734','calf bone, left: length; upper end; lower end fore-aft and across; least shaft',{'length':623,'upper_end':145,'lower_end_fore_aft':59,'lower_end_across':49,'least_shaft':32},'mm',A,'table p. 71')
m('astragalus_4734','ankle bone (OCR text, left joined to the tibia): height with the rising blade; width; fore-aft',{'height':125,'width':155,'fore_aft':88},'mm',A,'table p. 73',how='read in the text layer of the scan')
m('calcaneum_4734','small ankle bone: fore-aft, height, width',{'fore_aft':65,'height':53,'width':40},'mm',A,'table p. 72',how='read in the text layer of the scan')
m('metatarsals_4734','foot bones, left: length (I only the lower half exists)',{'I_lower_half':85,'II':270,'III':327,'IV':275},'mm',A,'table p. 75',note='II and IV look short beside III: in USNM 8423 II is 0.91 and IV 0.92 of III, here 0.83 and 0.84; see conflicts')
m('metatarsals_width_4734','foot bones: width of upper end, lower end, shaft',{'I':[None,38,None],'II':[60,72,42],'III':[64,80,40],'IV':[90,65,36]},'mm',A,'table p. 75')
m('toe_bones_4734','toe bones, left: length from the base outward; e = estimated by Gilmore; claw cores missing except toe I',{'I':[70,'70e (claw)'],'II':[120,80],'III':[110,'90e',66],'IV':[75,50,30,29]},'mm',A,'table p. 75')
m('metatarsals_8423','foot bones: length',{'II':320,'III':353,'IV':324},'mm',C,'table p. 75')
m('metatarsals_width_8423','foot bones: width of upper end, lower end, shaft',{'II':[67,76,45],'III':[67,80,38],'IV':[92,57,36]},'mm',C,'table p. 75')
m('toe_bones_8423','toe bones that exist',{'II-1':122,'III':[116,94,74],'IV-2':72,'IV-5_claw':'75e'},'mm',C,'table p. 75')
m('skull_4734','skull: front tip to the back of the joint ball; front tip to jaw joint; height; width at the back',{'premaxilla_to_condyle':605,'premaxilla_to_quadrate':640,'height_parietal_to_quadrate':355,'width_occiput':153},'mm',A,'tables p. 9 and 25',note='put together from loose bones; the head is the matter of head.json')
def part(d): d['measurements']+=M
