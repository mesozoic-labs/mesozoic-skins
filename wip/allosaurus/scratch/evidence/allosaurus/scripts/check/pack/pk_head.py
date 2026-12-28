"""Recommendation, head and surface parts. Shapes come from head.json, looks from surface.json; where they disagreed the head tables count."""
import json,copy,sys,math
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
import numpy as np
from pk_body import Hr,Ur,Sr,S,H,U,tag,F
R={}
h=copy.deepcopy(Hr)
SEC={q['x']:q for q in h['section_summary']}
xs=sorted(SEC); f=lambda k,x: float(np.interp(x,xs,[SEC[i][k] for i in xs]))
hp=Sr['head_placement']
h['crest']['height_above_roof_behind']={'bone':38,'with_horn':46,'range_bone':[33,45],'status':'estimated; 39 drawn on Gilmore 1920 Plate 3 fig. 2, which is this very animal'}
h['nasal_ridges']['status']='position estimated; lumps from Madsen Plates 1 and 2; trough depth chosen'
drop=('individual','changed_since_the_version_of_02_07_utc')
head={'frame':{'text':'millimetres; x forward along the upper tooth row, y left (tables give the left half), z up; origin in the middle between the two jaw joints, so x = 0, z = 0 is the line on which the lower jaw turns',
  'to_the_body':{'neck_joint_in_head_frame':hp['joint_ball_in_head_frame_mm'],'same_point_in_the_body_frame_m':hp['joint_ball_here'],'snout_down_deg':2.5,'range_deg':[0,20],'formula':'x = 2.245 + ((hx - 15) cos a + (hz - 196) sin a) / 1000; y = hy / 1000; z = 2.114 + (-(hx - 15) sin a + (hz - 196) cos a) / 1000; a = 2.5 degrees','check':{'jaw joint (0, 0, 0)':hp['jaw_joint_here'],'tip of the snout (652, 0, 100)':[2.877,0.0,1.990],'front of the lower jaw (629, 0, 50)':[2.852,0.0,1.941],'left eye (162, 78, 251)':[2.394,.078,2.163],'top of the left crest (200, 97, 333)':[2.436,.097,2.243]}}}}
for k in ('labels','sizes'): head[k]=h[k]
c=['x','top_midline_bone','roof_edge_bone_yz','widest_bone_yz','edge_of_upper_jaw_or_cheek_bone_z','jaw_bone_half_width','jaw_bone_lower_edge_z','top_midline_skin','roof_edge_skin_z','widest_skin_y','jaw_skin_half_width','jaw_skin_lower_edge_z']
head['section_summary']={'columns':c,'rows':[[q[k] for k in c] for q in h['section_summary']],'unit':'mm','status':'bone estimated, skin = bone + chosen thickness'}
for k in ('sections_skin_upper','sections_skin_lower_jaw','sections_note','skin_grid','sections_bone','lower_jaw_front_bone','openings','crest','nasal_ridges','behind_the_eye','jaw_joint','opening','eye','nostril','ear','lips','tongue','inside_of_the_mouth','neck_joint','nerve_openings','least_certain'): head[k]=h[k]
head['lips']['status']='chosen; reasons in the statements on lips. Corner of the mouth 26 mm behind the last upper tooth (x 288)'
head['posture']={'tooth_row_against_the_ground_degrees':{'standing alert':-2.5,'walking':-8,'range':[-20,0]},'status':'chosen; level balance canal gives about 0 to 10 degrees snout down (Witmer and Ridgely 2009, Marugan-Lobon et al. 2013)'}
R['head']=tag(dict(head,status='see each block',source='gilmore1920, madsen1976, chure_loewen2020, si_v8335, si_v2315, lei2023, hendrickx2015, lautenschlager2015, witmer2001'),'corrected','source of the crest height put right; mouth corner, eye, nostril and ear made the same in all tables; head posture follows the movement part; meets the neck within 8 mm')
t=copy.deepcopy(h['teeth'])
# second reader: the bases of neighbours cut into each other by up to 1.8 mm (bases of a jaw with 16 sockets on the 17 places of this animal); shortened until 1.5 mm stay free, as in V8335
def _free(row,gap=1.5):
    less=[0.]*len(row)
    for i in range(len(row)-1):
        a,b=row[i],row[i+1]; g=math.hypot(a['x']-b['x'],a['y']-b['y'])-(a['base_length']+b['base_length'])/2
        for k in(i,i+1): less[k]=max(less[k],gap-g)
    for q,l in zip(row,less): q['base_length']=round(2*(q['base_length']-l))/2 if l>0 else q['base_length']
_free(t['upper_left'])
_d1,_d2=t['lower_left'][:2]; _d1['base_length']=8.3; _d2['base_length']=10.5; _d2['x']=613.9; _d2['y']=12.8; _d2['tip_xyz']=[608.7,13.9,87.4]
ck=['id','x','y','z_bone_edge','base_length','base_width','length_out_of_bone_full_grown','grown_in','length_out_of_bone_now','beyond_gum','tip_xyz','leans_back_degrees','outer_face_turned_forward_degrees','visible_past_lip_mouth_open']
R['teeth']=tag({'frame':'head_mm','counts':t['counts'],'columns':ck,'columns_meaning':t['columns'],'upper_left':[[q[k] for k in ck] for q in t['upper_left']],'lower_left':[[q[k] for k in ck] for q in t['lower_left']],'shape':t['shape'],'places':t['places'],'left_and_right':t['left_and_right'],'bite':h['bite'],'status':t['status'],'source':'gilmore1920 Fig. 12, madsen1976, si_v8335, si_v2315, hendrickx2015'},'corrected','neighbouring teeth cut into each other by up to 1.8 mm at the base (3rd to 9th maxillary, first two lower ones): bases shortened to what fits between the measured places, second lower tooth moved 1.7 mm. Computed as cones: upper and lower rows do not touch when the mouth is shut; tips reach the pocket of the lower lip')
# face map, built anew from the head tables
E=lambda cx,cz,a,b,deg,n=28: [[round(cx+a*math.cos(q)*math.cos(math.radians(deg))-b*math.sin(q)*math.sin(math.radians(deg)),1),round(cz+a*math.cos(q)*math.sin(math.radians(deg))+b*math.sin(q)*math.cos(math.radians(deg)),1)] for q in np.linspace(0,2*math.pi,n,endpoint=False)]
old={p['id']:p for p in U['outlines']['face_map_left_side']['polygons']}
cr=[list(map(float,p)) for p in h['crest']['outline_with_horn_xz']]
strip=[[168,292],[169.5,285],[171,277.3],[173.4,269.4],[177.7,264],[182.1,258.5],[187.2,252.5],[195.2,248],[201.8,244.7],[206,249.9],[200.9,254.3],[191.8,259.1],[186,266.1],[186.3,279.6],[189,290.7],[197,295.5]]
base=[[205,295.3],[220,294.5],[235,293.2],[250,292.8],[266,294.2],[281,294.9],[300,295],[320,296]]
nr=[[q[0],q[2]+4] for q in h['nasal_ridges']['line_bone_xyz']]+[[322,303],[305,306]]
roof=lambda x: max(f('top_midline_skin',x),f('roof_edge_skin_z',x))
brow=[[x,round(min(z,roof(x)),1)] for x,z in ([172,292],[158,299],[140,309],[118,306],[98,300],[96,288],[112,274],[127,268],[136,276],[148,284],[168,285])]
root=[[x,round(f('edge_of_upper_jaw_or_cheek_bone_z',x)+12,1)] for x in (645,625,605,585,565,540,515,490,460,430,400,370,340,310)]+[[288,88],[262,78]]
j=h['lower_jaw_front_bone']; te=lambda x: float(np.interp(x,j['x'][::-1],j['tooth_edge_z'][::-1]))
low=[[644,34],[632,22]]+[[x,round(te(x)-35,1)] for x in (608,583,559,535,510,486,462,437,413,396)]+[[370,14],[343,27],[318,40],[290,52],[262,58]]
up=[[262,78],[240,66],[205,46],[160,28],[110,17],[72,14]]; dn=[[70,-14],[110,-14],[160,-6],[205,12],[240,38],[262,58]]
mid=[(590,185,5),(560,192,6),(500,207,7),(430,217,9),(340,220,12),(262,225,13),(200,235,15),(184,241,19),(162,247,23),(142,243,22),(118,230,18),(60,198,19),(0,164,21),(-30,140,22),(-45,120,22)]
FM=[('crest_bone_edge','upper edge of the bony crest',[list(p) for p in h['crest']['outline_bone_side_xz']],False),('crest_horn','horn field: crest in front of the eye and the strip along the front rim of the eye socket',cr+strip+base,True),('nasal_rim','middle line of the rough rim along the nose (18 mm wide), on the skin',nr,False),('brow','large thick scales behind and above the eye',brow,True),('patch_before_eye',old['patch_before_eye']['what'],old['patch_before_eye']['points'],True),
 ('eye_opening','opening between the lids, 38 x 30 mm, middle (164, 250), front corner 3 mm lower than the rear one',E(164,250,19,15,-4.5),True),('eye_ball','eyeball, 55 mm across (46 to 66), middle (162, 251)',E(162,251,27.5,27.5,0),True),('nostril','fleshy nostril, 28 x 13 mm, middle (608, 169), rising 30 degrees to the rear',E(608,169,14,6.5,-30),True),('ear','ear opening, 22 high x 16 wide, middle (-10, 150)',E(-10,150,8,11,0),True),
 ('mouth_line','line where the closed lips meet, up to the corner of the mouth (last point)',h['lips']['line_mouth_shut_xz'],False),('upper_lip_root','where the upper lip leaves the face: 12 mm above the tooth edge',root,False),('lower_lip_root','bottom of the pocket behind the lower lip: 35 mm below the tooth edge of the lower jaw, less at the front end and at the corner',low,False),('cheek_band','band of skin and gristle between cheek bone and lower jaw, behind the corner of the mouth',up+dn,True),('dark_band','dark band through the eye: 10 to 14 mm wide on the nose, 46 round the eye, 42 at the ear',[[x,z+w] for x,z,w in mid]+[[x,z-w] for x,z,w in mid[::-1]],True)]
FACE=dict(copy.deepcopy(U['outlines']['face_map_left_side']),polygons=[{'id':a,'what':b,'points':[[round(float(u),1),round(float(v),1)] for u,v in p],'closed':q} for a,b,p,q in FM])
FACE['note']='soft parts laid on the skull of USNM 4734 as put together in head.json (677 mm); rebuilt by the checker from the head tables, so that eye, nostril, ear, lips and crest stand at the same places in all tables'
FACE['figure']='figures/checked_face_map.png'
R['face_map_left_side']=tag({'frame':'head_mm: [x, z] of the left side','polygons':FACE['polygons'],'status':'chosen (soft parts), estimated (crest, rim)','source':'gilmore1920, head tables'},'corrected','built anew: the first version had the crest 6 mm too low, the eye 5 and the ear 24 mm too low, the mouth corner 38 mm too far forward and a cheek band that crossed itself')
# face text
u=copy.deepcopy(Ur); g=u['face']; g['frame']='head_mm. Shapes: recommendation.face_map_left_side; picture figures/checked_face_map.png'
cr_=g['crest']; cr_['place']='highest point at x 200: bone 333, horn 341 mm up; the front slope begins at x 342, rear end at x 166'
cr_['height']={'value':'top of the horn 46 mm above the bony roof behind it, about 41 mm above the skin there; share of the skull length 0.07','status':'estimated','reason':'bone 38 mm (39 on Gilmore Plate 3 fig. 2, this animal; 33 to 45 by three crests of the species) plus 8 mm of horn','range':[35,60]}
cr_['length']={'value':'155 mm along its grooved top edge; high part 90, with the front slope 165','status':'measured (edge), estimated (rest)','reason':'grooved edge of the left bone in Gilmore Fig. 8'}
g['nose_rim']['place']='x 320 to 540, line in head.nasal_ridges'
g['lips']['root']['reason']='upper: row of nerve openings (head tables); lower: the longest upper teeth reach 22 to 30 mm below the edge of the dentary when the jaws are shut, so the pocket is about 35 mm deep'
g['lips']['meeting_line']={'value':'upper lip hangs 25 to 27 mm below the tooth edge between x 440 and 565, 18 at x 345, 12 at the last tooth, 7 to 10 at the very front; points in head.lips.line_mouth_shut_xz','status':'chosen','reason':'the lower lip then covers the tips of the upper teeth'}
g['lips']['corner']={'value':'x 262, z 64 (x 230 to 285): 26 mm behind the last upper tooth','status':'chosen','reason':'behind the last tooth, in front of the band between cheek bone and lower jaw (Sharpe et al. 2025)'}
g['lips']['open_mouth']['value']='at the corner a fold of skin, stretched 40 to 60 mm high at 25 degrees of opening; bare crown past the lip about 35 mm at the front teeth 2 and 3, 18 to 29 mm on the big maxillary teeth, 10 and less from tooth 12 back'
g['gums']['reason']='no soft part known; the longest crown stands 54 mm out of the bone, 46 mm show below the gum'
g['tongue']['value']='flat, thick, tied to the floor of the mouth, tip round, not forked, 45 mm behind the front teeth; 52 mm wide at x 520, 84 at x 400 (sections in head.tongue)'
g['nostril']['value']='28 x 13 mm, long axis rising backward by 30 degrees (20 to 40), middle at (608, 26, 169): front lower corner of the bony opening; rim 3 mm raised and smooth; opens to the side and a little forward; behind it a soft hollow 2 to 3 mm deep (up to 9 defensible)'
e=g['eye']; e['place']={'value':'eyeball middle at (162, 78, 251), opening of the lids at (164, 105, 250): upper third of the socket, right behind the steep rear edge of the crest and 90 mm below its top','status':'estimated','reason':'rings of plates kept in this place in two skulls of A. jimmadseni; the lower part of the socket is not eye'}
e['ball']={'value':'55 mm','status':'estimated','reason':'ring of plates 47 mm across / 0.86','range':[46,66],'note':'the surface part used 60; both lie in the range'}
e['pupil']={'value':'round, 12 mm (11 in full sun, 17 in shade)','status':'chosen','reason':'living hunters of this height and birds have round pupils'}
e['opening']['value']='38 x 30 mm, a little pointed in front and behind, front corner 3 mm lower'
g['ear']={'value':'opening 22 mm high x 16 wide at (-10, 127, 150): behind the upper part of the quadrate, under the rear corner of the skull; eardrum 8 mm deep; a soft skin rim above it, no ear flap','status':'estimated (place), chosen (size)','reason':'place by the bones; size by living monitors and birds'}
g['patch_before_eye']['value']='skin sunk about 8 mm in the middle (5 to 14), soft edges over 15 to 20 mm; it does NOT show the holes of the bone as pits with rims'
R['face']=tag(dict(g,status='see each row',source='gilmore1920, ChureLoewen2020, Hieronymus2009, Sharpe2025, Witmer2001, Carr2017, Cullen2023'),'corrected','places and sizes put in line with the head tables')
if __name__=='__main__':
    for p in FACE['polygons']: print(p['id'],p['points'])
    print(len(json.dumps(R)))
