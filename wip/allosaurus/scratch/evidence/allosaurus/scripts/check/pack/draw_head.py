import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
from draw_lib import *
b=Board(2420,2110,2); blue=(0,85,200); br=(120,72,20); K=2.35
v=b.view(400,1062,K); FM=R['face_map_left_side']['polygons']; hd=R['head']
# skin outline, bones
v.fill(head_side_mm(),(200,215,240),.55,blue,1.8)
for k in('side_USNM4734_skull','side_USNM4734_orbit','side_USNM4734_antorbital_fenestra','side_USNM4734_maxillary_fenestra','side_USNM4734_lower_temporal_opening','side_USNM4734_naris'): v.line(O[k]['points'],br,1.7,True)
v.line(O['side_USNM4734_crest_outer']['points'],br,1.7)
j=np.array(O['side_DINO2560_jaw_shut']['points'],float); v.line(np.c_[j[:,0]*.81,j[:,1]*.81],(150,150,150),1.2,True)
lj=hd['lower_jaw_front_bone']; v.line(np.vstack([np.c_[lj['x'],lj['tooth_edge_z']],np.c_[lj['x'],lj['lower_edge_z']][::-1]]),(150,95,40),1.4,True)
# teeth of the table as cones
tc=R['teeth']['columns']; sh=R['teeth']['shape']; hh=[float(k) for k in sh['length_kept_at_height']]; kp=list(sh['length_kept_at_height'].values())
for row,col in((R['teeth']['upper_left'],(230,200,120)),(R['teeth']['lower_left'],(170,205,150))):
    for r in row:
        q=dict(zip(tc,r)); p0=np.array([q['x'],q['z_bone_edge']]); p1=np.array(q['tip_xyz'])[[0,2]]; f=np.linspace(0,1,14); c=p0+f[:,None]*(p1-p0); w=np.interp(f,hh,kp)*q['base_length']/2; v.fill(np.vstack([c+np.c_[w,0*w],(c-np.c_[w,0*w])[::-1]]),col,.8,(90,70,30),.8)
cols={'crest_horn':(150,90,20),'brow':(110,60,130),'patch_before_eye':(200,120,60),'eye_opening':(20,20,20),'eye_ball':(80,80,80),'nostril':(0,0,0),'ear':(0,0,0)}
for p in FM:
    P=np.array(p['points'],float); c=cols.get(p['id'],(200,0,90)); closed=p['id'] in cols or p.get('closed')
    if p['id'] in('crest_horn','brow','patch_before_eye','eye_opening','nostril','ear'): v.fill(P,c,.32,c,1.6)
    else: v.line(P,c,1.6,bool(p.get('closed')) or p['id']=='eye_ball')
v.line(hd['lips']['line_mouth_shut_xz'],(200,0,0),2.6)
for n,(x,z,tx,tz) in {'crest with horn, top x 200, z 341':(200,341,130,410),'rough rim along the nose':(480,281,470,372),'nostril 28 x 13, x 608, z 169':(608,169,610,330),'lids 38 x 30, x 164, z 250':(164,250,-40,410),'ear 22 x 16, x -10, z 150':(-10,150,-60,-75),'corner of the mouth x 262, z 64':(262,64,420,-120),'lips meet along the red line':(520,49,660,10),'thick scales behind the eye':(118,290,30,385),'patch before the eye':(300,200,560,395)}.items():
    v.line([[x,z],[tx,tz]],(90,90,90),.8); v.label(tx,tz,n,15,anchor='ma' if tz<z else 'mb')
v.dots([[0,0]],(0,130,0),5); v.label(6,-12,'jaw joint 0, 0',14,(0,110,0)); v.dots([[15,196]],(0,130,0),5); v.label(-20,214,'neck joint 15, 196',14,(0,110,0),'rm')
v.scale(-60,-128,5,20,'mm','100 mm')
b.text(16,8,'Left side of the head, mm (x 0 = jaw joint). Blue: skin from the tables. Brown: bones of USNM 4734 laid together again (Gilmore 1920) and the lower jaw. Grey: lower jaw of DINO 2560 x 0.81. Red: line where the lips meet',18)
b.text(16,32,'Teeth: table of 22 upper and 16 lower teeth of the left side, mouth shut (hidden behind the lips in life)',18)
# from above
t=b.view(330,1775,1.95); g=np.array(O['top_Madsen_composite']['points'],float)*677/738; t.fill(g,(130,130,130),.25,(120,120,120),1.2)
hw=np.nanmax(np.fmax(HU,HL),axis=1); o=np.argsort(gx); t.line(np.vstack([np.c_[gx[o],hw[o]],np.c_[gx[o],-hw[o]][::-1]]),blue,1.8,True); q=np.array(O['top_recommended_upper_jaw_bone']['points'],float); t.line(np.vstack([q,(q*[1,-1])[::-1]]),br,1.6)
ny=np.array(hd['nasal_ridges']['line_bone_xyz'],float)
for s in(1,-1):
    t.line(ny[:,:2]*[1,s],br,1.6); t.fill(ball([162,78*s],27.5),(60,60,60),.35,(30,30,30),1)
    for r in R['teeth']['upper_left']: k=dict(zip(tc,r)); t.fill(ball([k['x'],s*k['y']],k['base_width']/2),(230,200,120),.9,(90,70,30),.7)
    for r in R['teeth']['lower_left']: k=dict(zip(tc,r)); t.fill(ball([k['x'],s*k['y']],k['base_width']/2),(170,205,150),.9,(60,90,50),.7)
ce=np.array(sorted((float(k),float(w)) for k,w in hd['crest']['outer_edge_y'].items() if str(k).replace('.','').isdigit()))
for s in(1,-1):
    if len(ce): t.line(ce*[1,s],(150,90,20),2.6)
t.line([[-60,0],[660,0]],(160,160,160),.8); t.scale(520,-165,5,20,'mm','100 mm'); b.text(16,1410,'From above. Grey: skull of Allosaurus fragilis (Cleveland-Lloyd composite, Madsen 1976 plate 2) x 0.917. Teeth: yellow upper, green lower',18)
# from the front and cuts
f=b.view(2080,1850,1.75); h=np.array(O['front_recommended_whole_head_skin']['points'],float); f.fill(np.vstack([h,(h*[-1,1])[::-1]]),(200,215,240),.5,blue,1.8); s_=np.array(O['front_recommended_snout_skin']['points'],float); f.line(np.vstack([s_,(s_*[-1,1])[::-1]]),blue,1.2,True)
for x in('565','430','205'):
    P=np.array(hd['sections_skin_upper'][x],float); 
    for s in(1,-1): f.line(P*[s,1],{'565':(200,60,0),'430':(0,140,60),'205':(130,0,140)}[x],1.5)
for s in(1,-1): f.fill(ball([78*s,251],27.5),(60,60,60),.3,(30,30,30),1)
f.scale(-50,-128,5,20,'mm','100 mm'); b.text(1700,1165,'From the front, with cuts at x 565 (orange), 430 (green), 205 (purple)',18)
b.save(F+'figures/checked_face_map.png'); print(sorted(p['id'] for p in FM))
