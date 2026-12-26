"""Last pass over all texts of evidence.json: nobody who works from this file may be sent to the three older files, to tables that are not in it, or to a person's part."""
import re
SUB=[(r'outline plate_(\d\d)_side of skeleton\.json',r'outline plate_\1_side'),
 (r'base_middle_bone, forward_unit and up_unit given there','base, forward_unit and up_unit of its row in recommendation.plates.rows'),
 (r'pose of skeleton\.json','standing pose of this file'),
 (r'my plan on the body outline of the bone part \(work_skel/body\.json\)','my plan on the side view of the body in this file'),
 (r'\(outline plate_(\d\d)_side of the bone researcher\)',r'(outline plate_\1_side)'),
 (r'measured by the movement researcher \(movement\.json, plate_place_mount_x\)','see measurement plate_place_mount_x'),
 (r'surface\.json gives 380 from a leg length rule','a rule for track makers (leg length divided by 4) gives 380'),
 (r'surface\.json gives 177 x 270 from tracks','tracks alone give 177 x 270'),
 (r'in the RECOMMENDED skeleton of the bone researcher \(skeleton\.json, recommendation\.plates\)','in this file (recommendation.plates)'),
 (r'skeleton\.json \(over_vertebra\), checked by me: ','recommendation.plates.rows (vertebra), checked: '),
 (r'evened out by the bone researcher so','evened out so'),
 (r'plate lengths from skeleton\.json','plate lengths from recommendation.plates.rows (bone_length_mm)'),
 (r'in the recommended limits and poses, plates as placed in skeleton\.json','in the limits and poses of the first version, with the plates where the first version had them'),
 (r'at scan size, see surface\.json\)','at scan size)'),
 (r'380 mm \(surface\.json, leg length divided by 4\)','380 mm (first version of this pack: leg length divided by 4)'),
 (r'^skeleton\.json of the bone researcher, which follows the finds','the places of recommendation.plates, which follow the finds'),
 (r'^skeleton\.json: base middle','first version of this pack: base middle'),
 (r'The photographs, as the bone researcher does \(skeleton\.json\): plate 13','The photographs: plate 13'),
 (r'^movement\.json \(state of 21:30 UTC, plates_and_motion\)','first table of the motion part'),
 (r'^skeleton\.json \(state of 21:25 UTC, over_vertebra\)','first table of the bone part'),
 (r'\(bone part, skeleton\.json, SK_teeth_inset\)','(measurement SK_teeth_inset)'),
 (r'\(scan of Sophie, bone part\)','(scan of Sophie)'),(r'behind the tip on this head by the bone part','behind the tip on this head by the scan'),(r'behind the tip by the bone part','behind the tip by the scan'),
 (r'posed skeleton of the bone researcher of this pack \(work_skel/posed_joints\.json\)','posed skeleton of this pack'),
 (r'on the recommended skeleton of the bone researcher','on the posed skeleton of this pack'),(r'posed by the bone researcher','posed for this pack'),(r'the posed skeleton \(bone researcher\)','the posed skeleton'),
 (r'the bone researcher of this pack uses','this pack uses'),(r'by me and by the movement researcher','twice, independently'),(r', the surface researcher 371',', a second reading 371'),(r'Sizes measured by the surface researcher \(','Sizes measured on the photographs ('),
 (r' \(copy fetched by the surface researcher\)',''),(r'\(file of the other researcher\)','(616 mm, recommendation.plates)'),(r'\(90 mm in the surface part\)','(first version of this pack: 90 mm)'),(r'187\.5 deg \(movement part\)','187.5 deg (first version of this pack)'),
 (r'replaces plan_sole_\* and plan_hoof_\* of the surface part','replaces the first version'),(r'^outline plan_sole_hindfoot_right$','outline left_hind_sole and the edge above it'),(r'^outline plan_sole_forefoot_right$','outline left_fore_sole and the edge above it'),
 (r' They replace the older plan_sole_\* and plan_hoof_\* \(side views plan_hoof_\*_side still hold for the shape\)',' Side view of a hoof: outline plan_hoof_hind_III_side'),
 (r'Numbers for each plate in per_plate\.','Numbers for each plate: length_at_the_skin_mm in recommendation.plates.rows and the outlines plate_NN_living_horn.'),
 (r'compare with my own measurement of the photographs \(armour_table\)','compare with bone_height_mm, bone_length_mm and bone_thickness_mm_base_middle_top in recommendation.plates.rows, measured on photographs and scan'),
 (r'use P_1_height$','use bone_height_mm in recommendation.plates.rows'),(r'^plan for the feet \(chosen\); outlines plan_sole_\* and plan_hoof_\*$','shape of the hooves only (side view with the bone inside). Its soles are the older, larger ones: use outlines left_hind_sole to left_fore_hoof_II and chk_feet_final.png'),(r'known here only from the abstract that the surface researcher read','known here only from the abstract of the second one (Hayashi2012)'),(r'numbers in recommendation\.colours','numbers in the block colours'),
 (r'^columns: n, side, beside, length, turned_out, hand_beside, hand_ahead, hand_out$','columns: number, side, foot print beside the midline, foot length, turned outward, hand print beside the midline, hand print ahead, hand print farther out; m and degrees')]
SUB=[(re.compile(a),b) for a,b in SUB]
ONE={'.recommendation.starting_values.source':'recommendation.walk, joint_limits and small_rig of this file','ML10; movement.json':'ML10; recommendation.joint_limits','surface.json; own scan':'scan of the mount (M15-S1); measurements FOOT_sole and HAND_sole'}
def text(s):
    s=ONE.get(s,s)
    for a,b in SUB: s=a.sub(b,s)
    return s
def go(o,p=''):
    it=o.items() if isinstance(o,dict) else enumerate(o)
    for k,v in list(it):
        q='%s.%s'%(p,k) if isinstance(o,dict) else p+'[%d]'%k
        if q.startswith('.about'): continue
        if isinstance(v,(dict,list)): go(v,q)
        elif isinstance(v,str): o[k]=ONE.get(q) or text(v)
def run(E):
    go(E)
    for q in E['measurements']:
        if q['id']=='CHK_walk_standin': q['source']='M15-S1'; q['where']='own test: joints and masses of this file on boxes, moved by walk.py of the shared kit'
        if q['id']=='rhino_skin': q['note']='LIVING MODEL. White rhinoceros weighs 1,400 to 2,400 kg (cows 1,400 to 1,800), black rhinoceros 709 to 1,314 kg (RhinoMass2026, Table 2, free-ranging adults): the white one is the living animal of the mass of Sophie, the black one is lighter.'
        if q['id']=='rear_geometry':
            q['how']=q['how'].replace('0.115 m below the hip (Dempsey et al. 2025)','0.115 m below the hip'); q['check']='corrected'
            q['check_note']='the centre of mass used here is the mixed one of the first version. With the two published pairs of D25 (0.381 ahead and 0.134 below, 0.428 and 0.178) it lies 0.34 to 0.40 m ahead of the hips, still over the soles'
    G=E['recommendation']['individual']['against']; assert G[0].startswith('left fore leg, both hands')
    G[0]='left fore leg, both hands, left hip blade, right coracoid, tail vertebrae 4 to 19 and the bodies of 1 to 3, several neck ribs, some toe bones, 34 of the 36 chevrons and one large plate are replicas (M15)'
    for q in E['statements']:
        if 'down to 1.56 t the factor is 0.68 (0.64)' in q['statement']:
            q['statement']=q['statement'].replace('down to 1.56 t the factor is 0.68 (0.64)','down to 1.68 t the factor is 0.70 (0.66)'); q['evidence']='(1680/5000)^(1/3) = 0.70, (1680/5900)^(1/3) = 0.66'; q['check']='corrected'; q['check_note']='rule read again in the named source; computed again for 1,680 kg (0.68 and 0.64 belonged to 1,560 kg)'
def left(E):
    out=[]
    def w(o,p):
        if isinstance(o,(dict,list)):
            for k,v in (o.items() if isinstance(o,dict) else enumerate(o)): w(v,p+'.'+str(k))
        elif isinstance(o,str) and re.search(r'(skeleton|surface|movement)\.json|work_skel|(bone|movement|surface|other) researcher|per_plate|armour_table|base_middle_bone|plan_sole_|over_vertebra|P_1_height',o): out.append((p,o[:200]))
    w({k:v for k,v in E.items() if k!='about'},''); return out
