"""Writes BRIEF.md from evidence.json (tables) and the text below."""
import json, re, numpy as np
from scipy.interpolate import PchipInterpolator as PC
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; E=json.load(open(P+'evidence.json')); Q=E['recommendation']; L=[]; w=L.append
def T(head,rows): w('| '+' | '.join(map(str,head))+' |'); w('|'+'---|'*len(head)); [w('| '+' | '.join('' if c is None else (f'{c:g}' if isinstance(c,(int,float)) else str(c)) for c in r)+' |') for r in rows]
S=Q['stations']; J=Q['joints']
w('''# Keuppia levante: brief for sculptor and rigger

Small octopus from Lebanon, about 95 million years old. Life size, 316 mm from the rear end to the tips of straight arms (estimated). All tables come from `evidence.json` in the same folder; the tables there are longer and machine-readable (`recommendation`). The figures are private working copies: never publish them.

- **Labels.** *measured*: a source was opened and gives the number, or it was measured on a photograph with a scale. *estimated*: scaled, computed, taken over from a living octopus, or known only second-hand. *chosen*: nothing settles it. A label in a heading holds for the whole section unless a line says otherwise.
- **What is real:** the outline of the squashed body, eight arms with two rows of round suckers without rings, eye capsules, mouth mass, ink sac, gills, two shell blades with striped crusts [fuchs2020]. **Nothing is known** of skin, colour, web, funnel, living thickness, movement, or the outline of a fin.
- **Which individual.** Fossil numbers come from the holotype MSNM i26320a unless another is named. Its body edge and shell were traced on the photograph; arms, eyes, mouth mass, ink sac and gills follow the authors' DRAWING laid over the photograph. Its scale is known to 3 % (ruler in the photograph: 110.3 mm where this pack uses 112.3).
- **Frame.** Millimetres. Origin = mouth, middle of the arm crown. x toward the arms, y to the animal's left, z to the back. Rear end at x -128. The animal swims toward -x. (Nanaimoteuthis uses the opposite x.) ML = rear end to the middle between the eyes = 112 mm. Arms I next to the back, II, III, IV next to the belly. D = rim diameter of a sucker.

## 1. What the check changed
''')
T(['part','first version','now','why'],[
 ['suckers beyond 45 mm','3.3 mm at 48, 1.7 at 90 mm; 118 in a row','**3.6 and 2.05 mm; 98 in a row**','the circles of the drawing are a symbol; the photograph shows 4.2 mm at 41 to 87 mm'],
 ['shell blades','19 mm long, pair 37 mm wide','**16 to 17 mm, pair 32 mm**','wrong scale; the close-up has its own ruler'],
 ['beak','14 mm','**10 x 8 mm**, hidden','must fit into a mouth mass of 15.9 x 11.2 mm'],
 ['funnel','middle line from z -11','**from z -7.5**','the old tube came through the wall below the mantle edge'],
 ['eye dome','"2.8 mm proud"','**5.9 mm over the skin round it**','2.8 mm counts from the widest place of the head'],
 ['neck bend, all three joints','80 deg','**110 deg**','resting poses need it; a living octopus shows about 120'],
 ['ground poses','mantle floated beside the head','one body line of 128 mm','the parts must hang together'],
 ['neutral pose','two steps per arm 4 % short','exact to 0.05 %','joint places and pieces must agree'],
 ['weight / water inside','173 g / 24 cm3','**170 g / 33 cm3**','one jet alone moves 29 cm3'],
 ['K. hyperbolaris','mantle 114 mm','68.9 x 37.2 mm','wrong magnification; another species, not used for sizes']])
w('\n## 2. Size\n'); T(['what','mm','label','defensible','basis'],[[r[0],r[1],r[3],f'{r[4][0]:g} to {r[4][1]:g}',r[5]] for r in Q['lengths']['rows']])
w('Other sizes: multiply all lengths by one factor, weight by its cube. The colour dots never scale (section 9).\n\n## 3. Body: stations (estimated from the fossil outline)\n')
B=S['body']['rows']; h=len(B)//2; T(['x','half width','half height','on the slab','','x','half width','half height','on the slab'],[[B[i][0],B[i][2],B[i][3],B[i][5],'',B[i+h][0],B[i+h][2],B[i+h][3],B[i+h][5]] for i in range(h)])
w('''Ellipses with their middle on z = 0; run a smooth curve through the rows. Living half width = slab x 0.79 (mantle) or 0.84 (head). Why: a round bag pressed flat gets wider; the same girth (144 mm) gives 50 x 42 mm. Extremes: 43 (flat tube) and 63 mm (no spreading). Living octopuses are broader still (0.46 to 0.68 of ML), so 50 mm is the slender end and **50 to 58 mm is equally defensible**: keep the width a parameter.
The rear end is broad and round, never pointed. No neck, no collar: the narrowest place (x -24) still has 0.70 of the greatest width (measured).

## 4. Joints and limits

Body chain (chosen; pieces add up to 128 mm):
''')
T(['joint','child of','x','piece to the next','limit each way, deg','note'],[
 ['root','-',-40,'-','free','1.6 mm behind the centre of mass (x -38.4)'],['neck_rear','root',-40,16,'down 35, up 10, side 13','head against mantle'],['neck_mid','neck_rear',-24,16,'down 40, up 10, side 13','eyes hang here'],['neck_front','neck_mid',-8,8,'down 60, up 10, side 14','turns the arm crown at x 0'],
 ['mantle_1','root',-60,28,20,'20 mm behind the root'],['mantle_2','mantle_1',-88,25,20,'widest place'],['mantle_3','mantle_2',-113,15,20,'fins hang here; the chain ends at x -128']])
w('''All three neck joints together: down 110, up 30, side 40, roll 20 deg (chosen). At 60 deg on the front joint the belly side of the crown gets crowded: smooth weights, funnel pushed aside.
Squeeze of the mantle = scale of width and height, 0.80 to 1.10 (estimated), full from x -120 to -40, fading to nothing at x -24 and -128. Length factor 0.97 to 1.05.
''')
o={r[0]:r for r in J['others']['rows']}
T(['joint','child of','point (left)','limit','label'],[
 ['eye','neck_mid','(-15.6, 13, 8)','ball turns up to 80 deg either way so that the slit stays level','estimated [hanke2019, second-hand]'],
 ['funnel_1 / funnel_2 / tip','neck_rear','(-34, 0, -12.8) / (-24, 0, -16.5) / (-14.5, 0, -20)','down and back 130, up 15, side 90 deg; mouth of the tube 0.1 to 1.0 of its area','chosen'],
 ['fin_root','mantle_3','(-112.25, 16.7, 7.25), hinge from (-102.5, 20.2, 8.9) to (-122, 13.2, 5.6)','up 45, down 45, folded back 80 deg','chosen'],
 ['fin_tip','fin_root','(%g, %g, %g), 9 mm out'%tuple(o['fin_tip'][2:5]),'up 45, down 45, twist 25 deg','chosen']])
w('\nArm joints (chosen) and suckers (estimated) of one arm, the same for all eight:\n')
A=J['arm']['rows']; U=Q['suckers']['table']['rows']; rows=[]
A=A+[['tip',188.0,None,0,0,0,None,None]]; A[-1][4],A[-1][5]=S['arm']['rows'][-1][2],S['arm']['rows'][-1][3]
for i in range(max(len(A),len(U))):
    a=A[i] if i<len(A) else ['']*8; u=U[i] if i<len(U) else ['']*7
    rows.append([a[0],a[1],a[3] if a[3] else '-',a[4],a[5],a[6] if a[6] else '-','',u[0],u[2],u[3],u[4],u[5],u[6]])
T(['joint','mm from mouth','piece','arm width','height','limit deg','','mm from mouth','sucker D','spacing','stalk off middle','rim off middle','count in row'],rows)
nz=Q['neutral_pose']['arms']
w(f'''
Pieces add up to 188.0 mm. Bend in any direction; twist 12 deg per joint, 120 in all; stretch +40 %, shortening -25 % with the volume kept (chosen; in swimming at most 5 %).
Arm bases: middle lines on a ring of 11.5 mm round the mouth at x 0, at 22.5, 67.5, 112.5 and 157.5 deg from the back, left and right mirrored (chosen). The sucker side faces the middle axis; the backs of the arms run on into the skin of the head.
**Neutral pose for sculpting and skinning** (chosen): body straight; each arm piece at an angle to the body axis of 24 deg up to 20 mm from the mouth, 16 at 60, 12 at 120, 17 at the tip (read at the middle of the piece). Tips at x {Q['neutral_pose']['reach_x']:g}, {Q['neutral_pose']['radius_at_the_tips']:g} mm from the axis. All 8 x 15 points: `recommendation.neutral_pose.arms`.

## 5. Head, eyes, funnel, mouth

- **Eyeball** 15 mm (14 to 15.6; estimated: pressed capsules 14.2 and 15.6 mm long, measured on the drawing). Centre (-15.6, +-13, 8). Looks sideways and 10 deg up (chosen). Dome 18 mm across, 42 mm over both eyes against 36.4 beside them (estimated).
- **Opening** 10.5 x 8 mm, a little flatter below (estimated: 0.57 of the dome as in *Octopus vulgaris* [hanke2019]; 0.116 of ML in *O. bimaculoides* [allen2014] would give 12.8). Skin ring round it 1.5 mm wide (chosen).
- **Pupil by day**: level black bar 7.2 mm wide, 1.2 high in the middle, 2.3 at the flared ends (estimated) [hanke2019, soto2020]; outline `pupil_recommended_day`. Not round, not W-shaped. Just behind it a round lens of 6 mm diameter, seen only as a dark glassy depth (chosen). No white of the eye, no eyelids, no horns.
- **Funnel** (chosen): middle line (-52, 0, -7.5), (-43, 0, -9.5), (-34, 0, -12.8), (-24, 0, -16.5), (-14.5, 0, -20); width x height 19 x 10, 17 x 10, 15 x 9.5, 12 x 9.5, 9 x 9 mm. The first two rows are inside the mantle; 20.8 mm are free (13 to 34). Wall 0.9 mm, rounded lip.
- **Mantle opening** (chosen): only below and at the sides. Edge at x -36 in the middle of the belly, -32 at the sides, upper ends at half height; 54 mm along the curve (40 to 73). Lip 1.0 mm thick, it bulges 1 to 2 mm over the funnel. On the back head and mantle are one skin (measured) [donovan_fuchs2016].
- **Mouth**: a dark dimple 2 to 4 mm wide with pleats, two soft lips, the outer one 5 mm across (chosen). Beak 10 x 8 mm (8 to 12), hidden. Mouth mass 15.9 x 11.2 mm behind it (measured on the drawing).

## 6. Arms and web

- Mean length 188 mm from the mouth. The four arms that reach a tip: I left 193.8, II left 186.8, III left 180.4, IV left 188.3; curled: IV right 168.0, III right 158.9; cut off: I right 109.6, II right 150.7 (measured, along the authors' drawing). Let the pairs differ: I 194, II 187, III 182, IV 188 mm (chosen).
- Published 202 mm [fuchs2009, second-hand] counts from about the EYES. From the mouth it is 188.
- Even for the first quarter, 0.57 of the base thickness at half the length, long thin tip: no straight cone. One arm 5.53 cm3 (estimated).
- Section nearly round, back a half circle, sucker side flatter; a shallow zigzag valley 0.3 to 0.5 mm deep between the rows, no keel (chosen) [olson2025, west_wardill2025]. Skin 0.35 to 0.6 mm thick (estimated).
- **Web** (chosen): middle of the edge at 26 mm (I-I), 28 (I-II), 28 (II-III), 26 (III-IV), 20 (IV-IV) from the mouth; range 15 to 40. It meets the arm sides at 1.3 times that, then runs on as a skin crest 0.8 mm high that fades at half the arm. Hollow edge. Thickness 1.0 at the arms, 0.6 half way, 0.35 near the edge, border 0.5 mm. It follows arm joints 1 and 2. Reason: 0.15 of the arm as in Palaeoctopus [woodward1896]; bare rock lies between the arms of the holotype from 24 to 43 mm outward.

## 7. Suckers

- Two rows (measured: LI2011 in ultraviolet light [donovan_fuchs2016]), round, on short stalks. **No horny rings, no teeth, no cirri** (measured) [fuchs2020].
- Sizes: table in section 4. Largest 4.94 mm at 19 mm from the mouth, +-30 %. Basis: published 5 mm at the base (second-hand), arcs of 4.2 mm on the photograph, 3.0 mm on a 7 mm muscle strip in LI2011. They are SMALL: 0.044 of ML, living bottom octopuses 0.05 to 0.145.
- 98 in a row, 196 per arm (132 to 282; living 103 to 302 [amor2014, gonzalez2018, zheng2022]). Spacing 1.2 D (1.0 to 1.8). Row 2 is shifted by 0.33 of the spacing (0.08 to 0.5): one parameter. Every sucker with place and size: `recommendation.suckers.positions`; its offsets are signed, + = row toward the back.
- The first two suckers stand one behind the other on the middle line (8 and 12.3 mm), the rows are apart from 17 mm on. Rims reach 0.7 mm beyond the arm between 17 and 36 mm, nowhere else.
- Shape as shares of D (estimated from living suckers [tramacere2013, kier_smith1990, olson2025]): stands 0.65 above the arm (0.8 under 1.5 mm), leans 12 deg outward, pale dish 0.84 across, dark round hole 0.21, soft rim bead 0.08 wide, waist of the stalk 0.80 wide and 0.3 behind the rim, 40 low scallops on the rim, 20 radial grooves (bump map). Half profiles for free and attached suckers: `profile_free`, `profile_attached`. Attached: rim 1.18 times wider, flat.

## 8. Shell and fins

- **Shell, hidden** (measured): two blades 16.2 and 16.6 mm long, 9.0 and 8.2 wide, rear tips 4.5 mm apart, 2.5 mm in front of the rear end, spanning 32 mm; on each a striped crust 9.6 x 7.7 and 7.7 x 7.9 mm. In the living body along the back under 1 to 2 mm of skin: `shell_inside.place_in_the_living_body` (estimated). Outside nothing shows but a slightly flatter, smoother back over the last 15 mm.
- **Fins: an inference, about 6 to 4 for them. Build them as a separate part that can be switched off, with finished skin under it.** For: the crusts are read as fin cartilage, the family diagnosis lists fins, Palaeoctopus has them [fuchs2020, woodward1896]. Against: no fin outline in any Keuppia, the same crusts in the finless Styletoctopus, "they didn't have these structures" (lead author 2009 [press2009]).
''')
T(['share of the length','rear edge x','front edge x','y','z','breadth','thickness'],S['fin_left']['rows'])
w('''Fin size (chosen, after Palaeoctopus x 1.5): length 20.1 mm (15 to 28), root 20.7, 208 mm2 each, 72.9 mm over both. Held flat to the sides, raised 10 deg. Inner 0.4 stiff, outer 0.6 bends in a wave; edge radius 0.25 mm. Outline: `recommended_fin_left_top_view`.

## 9. Skin and colour (chosen after named living octopuses)

Look: smooth, firm, fine-grained octopus, like a living *Callistoctopus* [zheng2022] or *Tremoctopus* [jimenez2021]. No warts, no cobbles, no horns: those belong to bottom octopuses, and even these go smooth when they swim [roper_hochberg1988]. Grain and wave = spacing / height in mm. Dots = colour organs per mm2, "dark" = the ones a photo shows, "open" = share that is open.
''')
sm=[r for r in Q['surface_map']['rows'] if r[0]!='horns_over_eye']; f2=lambda v:'-' if not v or (v[0]==0 and v[1]==0) else (f'{v[0]:g} / {v[1]:g}' if v[0] else f'- / {v[1]:g}')
T(['region','grain','wave','shape','sRGB','dots','dark','open'],[[r[0].replace('_',' '),f2(r[2]),f2(r[3]),r[4],' '.join(map(str,r[6])),r[7],r[8],r[9]] for r in sm])
w('''Other colours: iris 224 166 72 above, 188 170 140 below, like a mirror; pupil 10 10 12; sucker dish 222 216 206 (never pink), rim 190 152 132, hole 104 88 82; web strands 232 226 216; inside of the mantle 222 206 192, of the funnel 184 160 142; beak 40 26 20; outer 0.6 of the fin 212 196 178, see-through; silver sheen 188 206 212, 15 % on the belly. Soft dark clouds 108 66 50 (6 to 10 on the back, 8 to 15 mm, 25 %), pale spots 206 178 150 (10 to 20, 2 to 4 mm, 20 %).
Dots: closed 0.02 to 0.04 mm; open yellow and orange 0.06 to 0.12, red-brown 0.10 to 0.20, dark brown 0.15 to 0.30 mm (estimated [hadjisolomou2021, second-hand]). Shares 35, 30, 22, 13 %. Colours 204 150 62, 190 104 52, 126 60 44, 66 36 30. **They keep this size whatever the size of the model.** Paint EITHER the average colours above OR the lighter "skin between dots" (`colours.other`) plus dots, never both.
Light in the flesh: radius 2.0 / 1.2 / 0.8 mm (red / green / blue), weight 0.3, last quarter of the arm 0.6. Web lets 0.62 / 0.45 / 0.30 through near the arms and 0.85 / 0.82 / 0.75 in the outer half. Under water roughness 0.6 and almost no shine; wet highlights belong to air.

## 10. Weight

170 g on a scale (95 to 245), 204 g moving with its water (130 to 290), 33 cm3 of water in the mantle at rest width, 40 at the widest, 11 at the narrowest (estimated: volume of the tables, density 1.05). Weight in water 1 % = 17 mN, the light end of 0.9 to 5.4 % [becker_warren2015, abstract]. No published weight exists.

## 11. Motion: the loop (timing measured on living octopuses, so only estimated for Keuppia)

Rear end first, arms trailing, gentle jets, one fin beat per jet. Four jets of 1.30, 1.42, 1.28, 1.40 s with 14, 11, 15, 12 % loss of width: 5.4 s, 0.67 m, 0.124 m/s (0.08 to 0.19). One jet 1.35 s (1.0 to 1.8). The squeeze is SLOW (0.65 of the cycle), the refill QUICK (0.35) [amodio2021]. An own force balance of the checker gives 0.127 m/s and 1.53 mantle lengths per jet, as filmed.
''')
j=Q['motion']['jet_cycle_table']; T(['phase','mantle width','funnel mouth','gape mm','speed / mean','pitch deg','arm fan deg','fin root deg','fin tip deg'],[[r[0],r[1],r[4],r[5],r[6],r[8],r[9],r[10],r[11]] for r in j['rows'][::2]])
w('''Mean jet; all 21 rows are in `motion.jet_cycle_table`. Funnel fixed 20 deg below the body axis (15 to 30). Mantle length factor 1.000 to 1.009. Pitch = mantle end higher than the mouth. Fan = half the angle between the outermost arms.
- Whole body: yaw 1.5, roll 2, slow pitch 0.6 deg over the loop, heave 1 mm, head slides 2 mm toward the mantle in the squeeze (chosen, but heave estimated).
- Arms: two loose bundles left and right. Fan opens in the refill, closes in the squeeze, running from base to tip in 0.15 of a cycle. A wave of 5 deg at the tip runs down each arm. Two tips are lightly hooked. Each arm turns by 10 to 34 deg in all (filmed: 7 to 49 [bluecrab2025]). Points of all arms at 20 phases, exact lengths, at least 3 mm apart: `motion.arms_in_the_loop.centre_lines_mean_jet`.
- Fins: rear edge 0.18 of a cycle behind the front edge, tip 0.10 behind the root, left 0.03 behind the right [bartol2018]. Fold them back only in the escape jet.
- Breathing at rest: 1.7 s per breath awake, width +-2.5 %; 2.0 s asleep, +-1.7 %; filling takes 0.36 of it; the opening gapes 6 mm at the sides (estimated) [pophale2023, dicosmo2023].
- If the physical animal weighs 2 to 3.5 % in water it must squeeze 16 to 18 % every 1.1 to 1.2 s: `motion.loop.if_it_weighs_more`.

## 12. Poses (chosen; arm points and body lines in `recommendation.poses`)
''')
Gp=lambda k:Q['poses'][k]['body']
T(['pose','use','what matters'],[
 ['trail_full, trail_squeezed','ends of the loop','fan 14 and 5 deg; mantle factor 1.03 and 0.90'],
 ['escape_jet','flight','arms straight and pressed together, fins folded, factor 1.09 to 0.85, 0.75 s per jet, 0.40 to 0.46 m/s, one ink cloud [huffard2006]'],
 ['umbrella_open, umbrella_closing','arm stroke','1.8 to 2.0 s, opening to closing 2.5 to 1, bases close first, tips last [kazakidi2015, kennedy2020]'],
 ['defence_jet','threat','front arms raised and coiled, suckers outward [amodio2021]'],
 ['rest_awake','sitting','mouth 44 mm above the ground; body bends 45, 35, 30 deg at x -8, -24, -40 and -20 at -88; mantle height x 0.9; eyes at (-6.2, +-13, 62.0); top at 73 mm'],
 ['crawl','walking on the arms','mouth at 44 mm; bends 45, 27, 20 and -12; mantle hangs 18 mm above the ground; one step takes 20 to 68 s in a cold deep-sea octopus [katija2025]'],
 ['rest_asleep','sleeping','mouth at 20 mm; bends 60, 35, -7; mantle on the ground; eyes at (-5.8, +-13, 38.0), pupil a narrow slit that slants [pophale2023]']])
w('''Awake on the ground the head points 25 deg down: turn the balls back so that the slit stays level. Ground at z 0; where suckers face down lift the arm by 0.6 D or press them flat. Test for the weights: `motion.every_joint_once_to_its_limits`, one arm at a time.
Caption: "Nobody has seen Keuppia move. The jets are timed on living octopuses; that it trailed its arms and steered with small fins is an inference."

## 13. Setting (chosen after the rocks [maksoud2025, garassino1994, hay1903])

Open water 2 to 5 m above a pale, flat lime mud, 30 to 40 m deep, about 30 deg C at the surface (estimated; 29 to 33 in an abstract [ovechkina2025]). Daylight there: red 0, green 0.12, blue 0.37 of the surface light (estimated from clear-water values [wozniak1991]). Water 26 104 146, lighter above. Company from the same beds: loose shoals of *Osmeroides* (5 to 6 cm), swimming shrimps *Carpopenaeus* (4 to 9 cm). No reef, no sea grass, no den: the bottom had no oxygen.

## 14. Common mistakes in reconstructions of this animal
''')
for s in ('63 mm taken as the living width: it is the width of the squashed fossil','arms started 112 or 114 mm in front of the rear end: the mouth lies at 128 mm','202 mm of arm counted from the mouth: from there it is 188','squid features: pointed rear end, big triangular fins, sucker rings, hooks, two long tentacles, a round or W-shaped pupil','features of finned deep-sea octopuses: cirri, web to the arm tips, one row of suckers, jelly body','reef-octopus features: warts, horns over the eyes, long whip arms of 3 to 4 mantle lengths, big suckers','a neck or a collar all round; the mantle opening on the back','suckers in exact pairs of equal size to the tip, pink dishes, or standing beside the arm','arms like stiff cones, all alike, all in one plane, or streaming like ribbons','resting or lifted arms curled with the suckers inside','a quick squeeze and a slow refill: it is the other way round','fins that row the animal along, or fins shown as a fact','the shell drawn as a visible ridge','skin with large cells or smooth paint: at 0.3 m distance one sees dots 0.1 to 0.3 mm wide'): w('- '+s+'.')
w('''
## 15. Checks for the finished mesh

- [ ] Rear end to mouth 128 mm, to the eye centres 112 mm; arm 188 mm along its middle line; total 316 mm (each within 1 %).
- [ ] Sections against section 3; girth at x -88 = 145 mm; body volume 142 cm3, whole outer volume 196 cm3.
- [ ] 8 x 196 suckers, no rim cuts another, none floats; 4.9 mm at 19 mm, 2.0 mm at 92 mm from the mouth.
- [ ] Mirror symmetric without the chosen differences; no arm on the middle line; two rows on every arm to the tip.
- [ ] Fins off: closed skin without a scar. Mouth of the funnel and mantle opening are open, 0.9 to 1.0 mm lips.
- [ ] Every joint to its limit once, no tear, no crossing skin, volume of a bent arm within 5 %.
- [ ] Loop closes at 5.40 s; arms never closer than 3 mm; whole animal travels toward -x.

## 16. Figures to look at (in `figures/`)
''')
FG=[('recommended_three_views_over_the_fossil.png','START HERE: all tables drawn over the fossil, side, top, front'),('recommended_sucker_layout_checked.png','every sucker of one arm'),('holotype_keuppia_levante_uncropped_with_mm_ruler.png','the fossil with its ruler: judge sizes here'),('holotype_keuppia_levante_photo.png','the fossil, larger; its printed bar is 5 % too long'),('overlay_holotype_keuppia_levante_outline_on_photo.png','body, arms, eyes, organs traced'),('holotype_keuppia_levante_labelled_drawing_2009fig2B.png','the authors\' own labels'),('holotype_keuppia_levante_relief_map.png','course of the arms'),('holotype_keuppia_levante_shell_closeup_with_mm_ruler.png','shell blades and crusts'),('overlay_holotype_shell_blades_corrected_scale.png','size and place of the blades on the body'),('holotype_keuppia_levante_rear_end_fin_search.png','no fin is preserved'),('keuppia_levante_LI2011_arms_uv.png','arms and suckers in ultraviolet light'),('surface/keuppia_LI2011_suckers_overlay.png','sucker size, spacing, zigzag'),('keuppia_hyperbolaris_CRE045_with_mm_ruler.png','the sister species'),('palaeoctopus_newboldi_C32324_with_cm_ruler.png, overlay_palaeoctopus_body_fins_woodward1896.png','nearest relative with fins'),('surface/living_smooth_octopus_callistoctopus_zheng2022_fig5.png','MAIN reference for skin, web and colour'),('surface/recommended_colours_and_dots.png','target for the painter'),('surface/fresh_suckers_octopus_conispadiceus_fuchs2021_fig1i.png','MAIN reference for a sucker'),('surface/sucker_profile_recommended_over_sections.png','sucker profile over real sections'),('surface/web_edge_callistoctopus_zheng2022_fig2C_traced.png','web edge, sucker rows at the mouth'),('surface/arm_section_octopus_bimaculoides_olson2025_fig1a_traced.png','section of an arm with its sucker'),('surface/eye_pupil_octopus_vulgaris_hanke_kelber2019_fig1_traced.png','eye and slit'),('surface/living_patch_and_groove_octopus_bimaculoides_allen2014_fig9A.png','eye and funnel only; NOT the skin'),('swim_loop_recommended_mean_jet.png','the loop at six phases'),('swim_jet_cycle_octopus_vulgaris_amodio2021_9pictures.png','a living mantle through three jets'),('swim_jet_arm_fan_bluecrab2025_a.png, _b.png','opening and closing of the trailing arms'),('swim_launch_wild_octopus_vulgaris_9.4_to_12.5s_bluecrab2025.png','from the ground into the jet'),('poses_recommended_1_trailing_and_escape.png, _2_umbrella_and_defence.png','swimming poses'),('poses_recommended_3_rest_and_crawl_corrected.png','ground poses (the file without "corrected" is out of date)'),('rest_awake_and_asleep_side_octopus_laqueus_pophale2023_overlay.png','how a resting octopus sits'),('swim_arm_stroke_octopus_bimaculoides_kennedy2020_grid.png','umbrella stroke'),('crawl_muusoctopus_from_above_katija2025.png','crawling'),('main_model_against_the_evidence.png','the main project\'s body against this one')]
for a,b in FG: w(f'- `{a}`: {b}.')
json.dump([x.strip() for a,_ in FG for x in a.split(',')],open(P+'work_check/brief_figs.json','w'))
w('\n## 17. Sources (key: citation, DOI; opened how far)\n')
def cit(s):
    c=re.sub(r'\s+',' ',s['citation']); m=re.search(r'\b(1[89]|20)\d\d\b',c); y=m.group(0) if m else ''; a=re.split(r'[ ,]',c)[0]; rest=c
    return rest
OPN={'full text':'full','figures only':'figures','abstract only':'abstract','not opened':'NOT OPENED'}
short=json.load(open(P+'work_check/short_citations.json'))
grp=[('Keuppia and other fossils',['fuchs2009','fuchs2020','donovan_fuchs2016','fuchs2016_vestige','fuchs2021','fuchs2009_octobrachia','press2009','woodward1896','kear1995','rowe2022','whalen_landman2022','commbiol2026','klug2023','klug2021_nautilid','rowe2024','fuchs2016_locomotion','fuchs2016_vessels','kruta2016','sutton2016','schultze2010','trade']),
 ('Size and shape of living octopuses',['amor2014','gonzalez2018','zheng2022','onsoy_salman2022','vecchione_young1997','toll1985','muus2002','oshea1999','voss_pearcy1990','cirrate_rows','nixon2011','wail2026']),
 ('Skin, suckers, eyes, colour',['tramacere2013','tramacere2014a','tramacere2014b','tramacere2015','kier_smith1990','kim2026','kier2016','olson2025','olson2025_seg','west_wardill2025','imperadore2022','sonner2024','allen2014','gonzalez_bellido2018','hadjisolomou2017','hadjisolomou2021','chromas2025','hanke2019','soto2020','jimenez2021','sanchez2019','roper_hochberg1988','kier1989','jacques2013','nakayama2026']),
 ('Sea and company',['maksoud2025','hay1903','garassino1994','parry2015','miyashita2019','abraham2023','ovechkina2025','wozniak1991']),
 ('Movement',['amodio2021','bluecrab2025','huffard2006','pophale2023','kennedy2020','bennice2025','weidig2024','kazakidi2015','sfakiotakis2012','sfakiotakis2013','sciam2013','katija2025','levy_hochner2017','gutfreund1996','kier_stella2007','bartol2001','bartol2018','york2020','ganley2023','stewart2010','thompson_kier2001','gladman_askew2022','gladman_askew2023','gemmell2021','choi2026','vidal2018','kier_smith_miyan1989','finn_norman2010','golikov2023','roper_brundage1972','dicosmo2023','medeiros2021','noaa_ex1703','wells1987','wells_wells1982','wells_wells1985','wells_smith1985','hanassy2015','yekutieli2005','villanueva1997','seibel1998','trueman_packard1968','margheri2012','sumbre2006','levy2015','becker_warren2015','packard_wurtz1994'])]
src={s['id']:s for s in E['sources']}; used=set()
for g,ids in grp:
    w(f'### {g}'); used|=set(ids); it=[f"{i}: {short[i]}{', '+src[i]['doi'].replace(' (not checked)','') if src[i].get('doi') else ''} ({OPN[src[i]['opened']]})" for i in ids]
    for k in range(0,len(it),3): w('- '+' | '.join(it[k:k+3]))
print('sources missing in the groups:',set(src)-used-{'this_pack','main_model'})
w('- this_pack = calculations and drawings in `scripts/` and `scripts/check/`; main_model = `/home/user/mesozoic-labs/proportions/examples/keuppia_levante`.\n\n## 18. What could not be opened, and what stays open\n')
for s in ('**The original description of 2009 (Palaeontology 52: 65-81) could not be opened**, only a web copy of its figure 2. Its numbers (mantle 112 x 63, arms 202, arm base 10, largest sucker 5 mm) are second-hand; the first two fit the ruler in the photograph.',
 'Only abstracts: fuchs2016_locomotion, fuchs2016_vessels, ovechkina2025, wells1987, wells_wells1982, wells_wells1985, wells_smith1985, hanassy2015, yekutieli2005, villanueva1997, seibel1998, trueman_packard1968, margheri2012, sumbre2006, levy2015, becker_warren2015, packard_wurtz1994. Not at all: kruta2016, sutton2016, schultze2010, the film noaa_ex1703.',
 'No scan, no 3D model, no published weight and no colour photograph with a colour chart of any Keuppia was found.',
 '**Living width**: 50 mm is the slender end; 50 to 58 mm is equally defensible.','**Fins**: about 6 to 4 for them, own judgement; their size is borrowed from Palaeoctopus, whose own fin length is 18 to 31 mm depending on how one scales it.',
 '**Suckers**: size +-30 %, number 132 to 282 per arm; whether the rows alternate differs between the drawing (nearly paired) and LI2011 (zigzag).','**Web, funnel, mantle opening, skin, colour, eye height**: chosen, no trace in the fossils.',
 '**Weight in water**: 1 % is the light end; a muscular octopus of 3 % needs harder jets than the loop shows.','A second-hand blade length of 18 mm for K. hyperbolaris does not fit its photograph (14 to 15 mm); nothing here depends on it.'): w('- '+s)
txt='\n'.join(L)+'\n'; txt=re.sub(r'(\n\|[^\n]*\|)\n(?=[^|\n])',r'\1\n\n',txt); txt=re.sub(r'\n(?=### )','\n\n',txt); txt=re.sub(r'\n{3,}','\n\n',txt); open(P+'BRIEF.md','w').write(txt); print(len(txt.split('\n'))-1,'lines',len(txt)//1024,'kB')
