"""w7: recommendation part 2: colours, optics, eye, funnel, mouth, web, fins, setting, size effects, caption; conflicts; not found"""
import sys, json; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from db import *
d=load(); K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; R=d['recommendation']
def v(value,rng,basis,conf,source,note=''):
    assert basis in ('measured','estimated','chosen') and conf in ('high','middle','low')
    r=dict(value=value,range=rng,basis=basis,confidence=conf,source=source)
    if note: r['note']=note
    return r
SRC(d,'hadjisolomou2017','Hadjisolomou S. P., El-Haddad G. 2017. SpotMetrics: an open-source image-analysis software plugin for automatic chromatophore detection and measurement. Front Physiol 8: 106','10.3389/fphys.2017.00106','PMC5331055 (official open-data copy)','full text',K+'papers/hadjisolomou2017/full.txt','CC BY')
S(d,'chrom_layers','order of the colour organs in depth','In the squid Doryteuthis pealeii three layers: small yellow ones on top, red ones below, brown ones (as large or larger) lowest; the order "varies between cephalopod species". For Keuppia the same order is chosen.','introduction, after Bell et al. 2013','hadjisolomou2017','measured')
M(d,'bim_colour','colours of a living Octopus bimaculoides in daylight: mantle side middle; pale patches; dark grooves; head; web in shade; funnel; funnel tip',[[158,144,112],[215,204,179],[94,73,44],[180,142,62],[74,59,35],[125,94,47],[148,126,88]],'sRGB as printed','Octopus bimaculoides','allen2014','Fig. 9A','measured','medians of boxes on the photograph')
M(d,'tremo_colour','colours of a living open-water octopus: underside of the mantle middle, brightest tenth; web over water',[[193,205,220],[237,247,252],[148,137,133]],'sRGB as printed','Tremoctopus violaceus, female, mantle 135 mm','jimenez2021','Fig. 2B, G','measured','medians of boxes on video stills in daylight','silver underside, web see-through')
M(d,'eye_colour','iris of a living Octopus vulgaris under a warm lamp: gold upper part, lower part, corners; ring round the eye; pupil',[[254,178,41],[229,161,56],[209,126,19],[210,163,64],[12,12,14]],'sRGB as printed','Octopus vulgaris','hanke2019','Fig. 1A','measured','medians of boxes on the photograph','lamp is yellow: take some yellow out')
M(d,'ocon_colour','fresh sucker: dish, hole, rim band, dots on the rim, outer wall',[[181,181,179],[112,95,88],[156,107,96],[114,55,46],[145,120,122]],'sRGB as printed','Octopus conispadiceus','fuchs2021_f1i','Fig. 1i','measured','medians of boxes on the photograph')
c=lambda rgb,src,note='',conf='low': v(rgb,None,'chosen',conf,src,note)
R['colors']=dict(
 about='sRGB 0 to 255 as in white light, never with the blue of the water in it. NOTHING is known of the colour of Keuppia; every value is chosen after a named living octopus. Pattern: dark and warm above, pale below with a faint silver sheen, as in the open-water octopus Tremoctopus and the smooth Callistoctopus.',
 back=c([146,94,64],'arms and mantle of living Callistoctopus (144,98,52 to 109,80,53)'),
 mantle_end=c([122,76,56],'darker end as in most octopuses'),
 side=c([178,134,102],'between back and belly'),
 belly=c([216,204,190],'pale underside of Tremoctopus (193,205,220 in daylight), warmed'),
 belly_sheen=c([188,206,212],'"iridescent-silvery" underside of Tremoctopus','mix 15 % over the belly and lower sides, only where light grazes'),
 head_top=c([132,82,58],'head of Callistoctopus (116,78,51)'),
 eye_ring=c([204,158,86],'ring round the eye of O. vulgaris (210,163,64), less yellow','1.5 mm wide'),
 eye_bar=c([92,54,42],'dark eye bar of O. vulgaris','a soft bar 6 mm high from the eye to the arm base; optional'),
 arm_back=c([152,102,68],'arm back of Callistoctopus'),
 arm_side=c([186,146,114],'paler toward the suckers'),
 arm_far_half=c([166,122,86],'(156,117,81) in Callistoctopus'),
 arm_tip=c([172,122,94],'clear flesh with crowded closed dots','last 10 mm'),
 sucker_side=c([210,190,170],'underside of the arms of Callistoctopus, pale'),
 sucker_dish=c([222,216,206],'white suckers of living Callistoctopus; 181,181,179 in O. conispadiceus','slightly violet-white, never pink','middle'),
 sucker_rim=c([190,152,132],'156,107,96 in O. conispadiceus, white in Callistoctopus: chosen in between','outer edge only, broken up into 0.10 mm dots of 120,66,52'),
 sucker_hole=c([104,88,82],'112,95,88 in O. conispadiceus','','middle'),
 sucker_stalk=c([196,166,148],'145,120,122 in O. conispadiceus, lightened'),
 web_outside=c([158,114,84],'web of Callistoctopus at the arm bases','fades to 200,178,156 in the outer half, where it is see-through'),
 web_inside=c([212,196,180],'under side of the web'),
 web_strands=c([232,226,216],'white strands in the spread web of Callistoctopus','0.2 to 0.4 mm wide'),
 web_edge=c([134,90,64],'darker border in Callistoctopus Fig. 2C'),
 fin_upper=c([164,116,84],'inner 0.4 of the width as the back','outer 0.6: 212,196,178, see-through'),
 fin_lower=c([216,204,190],'as the belly, no dots'),
 funnel=c([202,186,164],'O. bimaculoides (125,94,47 in shade; tip 148,126,88), lightened'),
 funnel_inside=c([184,160,142],'chosen'),
 mantle_inside=c([222,206,192],'pale muscle seen through the open mantle edge'),
 iris_top=c([224,166,72],'gold iris of O. vulgaris, less yellow','mirror-like: thin bright layer','middle'),
 iris_low=c([188,170,140],'silver-gold lower half'),
 pupil=c([10,10,12],'black','','high'),
 lips=c([206,176,160],'pale flesh'),
 beak=c([40,26,20],'beak of Tremoctopus: black-brown edge','fades through 120,66,30 to clear; normally hidden','middle'),
 dots=dict(yellow=[204,150,62],orange=[190,104,52],red_brown=[126,60,44],dark_brown=[66,36,30],basis='chosen',source='hues of published octopus colour organs; 114,55,46 measured on O. conispadiceus'),
 clouds=c([108,66,50],'soft dark clouds','8 to 15 mm wide, 6 to 10 on the back, edges faded over 3 to 5 mm, 25 % strength'),
 pale_spots=c([206,178,150],'soft pale spots','2 to 4 mm, 10 to 20 on back and arm bases, 20 % strength; no rings, no stripes, no eye spots'))
R['optics']=dict(
 about='No published scattering value for octopus or squid tissue was found. Anchors: mammal muscle loses the direction of light after 0.94 / 0.83 / 0.71 mm, skin after 0.29 / 0.24 / 0.19 mm (red / green / blue; jacques2013). Living cephalopod muscle is clearer than mammal muscle, so the radii are about twice the muscle value.',
 body=v(dict(radius_mm=[2.0,1.2,0.8],weight=0.30),[1.0,4.0],'chosen','low','musp_muscle x 2',''),
 arms=v(dict(radius_mm=[2.0,1.2,0.8],weight=0.35),[1.0,4.0],'chosen','low','as the body',''),
 arm_last_quarter=v(dict(radius_mm=[2.5,1.6,1.1],weight=0.60),[1.0,5.0],'chosen','low','thin clear flesh','light passes right through the last 15 mm: edge glow against a bright background'),
 suckers=v(dict(radius_mm=[1.5,1.2,1.0],weight=0.35),[0.7,3.0],'chosen','low','whitish muscle, little pigment',''),
 web=v(dict(light_through_near_arms=[0.62,0.45,0.30],light_through_outer_half=[0.85,0.82,0.75],scatter_weight=0.5,radius_mm=[3.0,1.8,1.2]),'through 0.4 to 0.9','estimated','middle','call_web_clear, call_web_tint','use real see-through (alpha or thin-sheet transmission), not only scattering'),
 fins=v(dict(light_through_root=[0.25,0.15,0.08],light_through_middle=[0.55,0.45,0.35],light_through_outer_third=[0.80,0.74,0.66],scatter_weight=0.5,radius_mm=[3.0,1.8,1.2]),'-','chosen','low','fin_look, call_web_tint',''),
 gloss_under_water=v(dict(roughness=0.6,strength='almost none: skin and water bend light nearly alike'),[0.5,0.75],'chosen','middle','physics; same choice as Nanaimoteuthis','the shine of octopus photographs taken on a tray belongs to air'),
 gloss_in_air=v(dict(roughness=0.30),[0.25,0.35],'chosen','middle','living_smooth_octopus Fig. 5A shows sharp white highlights','only for a picture out of the water'),
 eye=v(dict(cornea='clear, thin, hardly seen',iris_roughness=0.25,iris_metal_like=0.6,pupil='black, no shine-back'),'-','chosen','middle','hanke2019 (reflecting cells in the iris)',''))
R['eye']=dict(
 ball=v(15.0,[14.0,17.0],'estimated','middle','eye capsules of the holotype 14.3 and 15.6 mm long (fuchs2009_fig2); living: 20 mm in a 205 g O. vulgaris, 0.185 x mantle length in Tremoctopus','diameter mm'),
 centre=v([-15.5,14.0],'-','estimated','middle','holo_eye_place','x behind the front of the mouth mass, distance from the middle line, mm; the fossil is squashed, so put the ball where the head is wide enough: outer edges 35 mm apart'),
 looks=v('straight sideways, tilted up 10 deg',[0,20],'chosen','middle','hanke2019 (eyes lateral)','keeps the pupil level with the horizon even when the body tilts; the eye can turn by up to 80 deg in total'),
 bulge=v('dome 18 mm across, 3 to 4 mm proud of the head',[2,6],'chosen','low','O. vulgaris opening = 0.57 x bulge',''),
 opening=v([10.5,8.0],[9.0,12.8],'estimated','middle','eye_opening_A, eye_opening_B, eye_opening_bim (0.116 x mantle length = 12.8)','width x height of the skin opening, mm; rounded, a little flatter below'),
 pupil_bright=v(dict(width=7.0,middle_height=0.5,end_height=1.6),[0.4,2.0],'estimated','middle','eye_opening_A x 10.5 mm','level slit with flared ends, upper edge bulging down; outline pupil_bright_vulgaris'),
 pupil_middle_light=v(dict(width=7.3,middle_height=1.9,end_height=2.9),'-','estimated','middle','eye_opening_B x 10.5 mm','RECOMMENDED for 30 to 40 m depth; outline pupil_middle_vulgaris'),
 pupil_dark=v('round, 9 mm',[6.5,10],'estimated','low','eye_pupil_area (6.5 mm in an animal with 65 mm mantle)','at night only'),
 lens=v(6.0,[5.5,7.0],'chosen','low','0.4 x eye diameter','round lens just behind the pupil; seen only as a dark glassy depth'),
 not_shown='no white of the eye, no W or U shaped pupil (cuttlefishes), no eyelashes, no hood')
R['funnel_and_mantle_opening']=dict(
 funnel=v(dict(free_length=22,width_at_root=16,width_at_tip=10,wall=0.9),[13,34],'estimated','low','free part 0.148 (Tremoctopus), 0.12 to 0.31 (Callistoctopus), 0.28 x mantle length (O. bimaculoides)','mm; under the head on the middle line, tip pointing forward and turnable to all sides; the movement colleague\'s numbers go first'),
 mantle_opening=v(dict(width=58,lip=1.0),[45,73],'estimated','middle','0.53 (Callistoctopus) to 0.66 (Tremoctopus) x mantle length','mm; only below and at the sides, closed on the back'))
R['mouth']=dict(
 seen=v('a dark dimple 2 to 4 mm wide in the middle of the sucker side, ringed by pleats; beak hidden',[1,6],'estimated','middle','mouth_look',''),
 lips=v('two soft rings, outer one 5 mm across',[4,8],'chosen','low','no lip data at this size found',''),
 beak=v('14 mm high inside, never more than the black tip (1 to 2 mm) visible',[12,15],'estimated','middle','beak_tremo x 110 mm; mouth mass 16 x 11 mm in the holotype sketch',''))
R['web']=dict(
 depth=v(dict(arms_I_I=36,arms_I_II=33,arms_II_III=29,arms_III_IV=25,arms_IV_IV=23),[20,48],'estimated','low','proportions of the five sectors from call_web_depth; mean depth 0.15 x arm in Palaeoctopus (faint trace), 0.16 to 0.25 x arm in living ones; here 0.12 to 0.19 x 190 mm','mm from the mouth to the middle of the web edge'),
 edge_shape=v('hollow curve, outlines web_edge_*','-','measured','middle','zheng2022 Fig. 2C',''),
 thickness=v(dict(at_the_arm_bases=1.5,half_way=0.7,just_inside_the_edge=0.35,border=0.5),[0.2,2.0],'chosen','low','no thickness of an octopus web was found','mm'))
R['fins']=dict(
 thickness_over_length=v([[0,0.15],[0.1,0.15],[0.2,0.14],[0.3,0.13],[0.4,0.11],[0.5,0.09],[0.6,0.08],[0.7,0.065],[0.8,0.05],[0.9,0.035],[1.0,0.02]],'0.12 to 0.24 at the root','estimated','low','between Stauroteuthis (muscle) and Cirroctopus (with skin and jelly), fin_thickness','fraction of the fin length from the root, thickness / fin length: for a fin 25 mm long 3.8 mm at the root, 2.3 half way, 0.9 at 0.9, 0.5 at the rim'),
 edge=v('rounded, radius 0.25 mm, crease 0.45 mm inside',[0.2,0.5],'estimated','low','fin_eupr_edge',''),
 surface=v('smooth, faint rays, dots only on the inner 0.4 of the upper side','-','estimated','middle','fin_look, fin_eupr_pigment',''),
 note='size, outline and place of the fins belong to the fossil team')
R['setting']=dict(
 place=v('open water 2 to 5 m above a pale, flat lime-mud floor at the rim of a small basin in the shelf, 30 to 40 m deep; Hadjoula, 95 to 94 million years ago',[20,100],'chosen','middle','set_depth, set_floor, set_water','the basin floors themselves had no oxygen: no living animal belongs ON the mud inside a basin'),
 temperature=v('about 30 deg C at the surface',[26,33],'estimated','middle','set_temp',''),
 daylight=v('at 30 m of clear water: red 0, green 0.12, blue 0.37 of the surface light; soft, from straight above, with a pale bounce from the floor',[0.05,0.7],'estimated','middle','exp(-k x 30) with k of water type IB',''),
 picture_light='To show the skin in its true colours light it with white lamps 0.3 to 1 m away, as an underwater photographer does, and let daylight fill from above in blue-green. With daylight alone a russet animal at 30 m is grey-brown.',
 background_srgb=dict(level=[26,104,146],up=[108,184,208],down_to_the_floor=[96,146,154],far_floor=[44,118,150],basis='chosen',source='clear tropical shelf water by the light values above'),
 visibility=v('25 m',[10,40],'chosen','low','oligotrophic water with plankton blooms now and then','flecks 0.2 to 2 mm, about 100 per m3'),
 floor=v(dict(srgb_under_a_lamp=[208,198,176],texture='flat, fine as flour, faint darker film; no ripples, no burrows, no shells'),'-','chosen','middle','light-yellow and grey laminated limestone; set_floor',''),
 company=[dict(name='Osmeroides pontivagus',size_mm=[50,60],how='loose shoal in open water'),dict(name='Acrognathus dodgei',size_mm=88,how='shoal'),dict(name='Carpopenaeus callirostris (shrimp)',size_mm=[40,90],how='swimming near the floor; natural prey'),dict(name='Odontochelion cretaceum (small shrimp)',size_mm=[30,40],how='swarm'),dict(name='Dorateuthis syriaca (squid-like)',size_mm='mantle 112, up to 241',how='far off in the blue'),dict(name='Nematonotus longispinus (thread fin)',size_mm=[170,200],how='single'),dict(name='Coccodus insignis (horned fish)',size_mm=80,how='close to the floor at the rim'),dict(name='Syrionautilus libanoticus (nautilus)',size_mm=57,how='in open water')],
 plants='none, or a few torn bits of green lime algae drifting; no sea grass, no kelp',
 avoid='coral reef, sea grass meadow, kelp, sand ripples, shell beds, deep-sea black, whales and modern reef fishes',
 honest='open water above a pale floor is right; a reef or a rock den is not supported by the beds')
R['size_effects']=dict(
 same_in_small_and_large='colour dots 0.02 to 0.3 mm, skin grain, skin of 0.35 to 0.6 mm on the arm, web border',
 grows_with_the_body='sucker diameter, patches (0.045 x mantle length in the reef look), eye (slower than the body), folds',
 sign_of_true_size='the dots: about 40 dark ones per mm2 or 800 across the 20 mm of a fingertip-sized area of 4.5 x 4.5 mm; at 31 cm the animal must show dots, not cells of an 8 m giant',
 texture='1 pixel = 0.05 mm shows the dark dots (0.15 to 0.3 mm); at 0.1 mm paint them as noise with 0.16 mm spacing')
R['caption']='Seen in the fossils: eight arms with two rows of round suckers without rings or fringe, eyes about 15 mm wide, a muscular body, an ink sac. Taken from living octopuses: skin, colour, web, funnel and pupil.'
save(d); print({k:len(x) for k,x in d.items()}); print(list(R))
