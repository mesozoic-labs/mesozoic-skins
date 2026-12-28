"""Writes BRIEF.md from evidence.json (all tables) and the sentences below. Run with python3 -I."""
import json, math
F = '/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
E = json.load(open(F + 'evidence.json')); R = E['recommendation']; J = R['joints']['points']; H = R['head']; CS = E['check_summary']; N = CS['numbers_and_shapes']
o = []; w = o.append
LB = {'measured': 'm', 'estimated': 'e', 'chosen': 'c'}


def lab(s):
    s = str(s)
    k = [x for x in ('measured', 'estimated', 'chosen') if x in s]
    return LB[k[0]] if len(k) == 1 else '/'.join(LB[x] for x in sorted(k, key=s.index)) if k else s


def g(x, n=3):
    if isinstance(x, str): return x
    s = '%.*f' % (n, x)
    if '.' in s: s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def f3(p, n=3): return ', '.join(('%.*f' % (n, x)).replace('-0.000', '0.000') for x in p)


def tab(head, rows, n=1):
    k = math.ceil(len(rows) / n)
    w('| ' + ' | '.join(list(head) * n) + ' |'); w('|' + '---|' * (len(head) * n))
    for i in range(k):
        c = []
        for a in range(n):
            j = a * k + i
            c += [str(x) for x in rows[j]] if j < len(rows) else [''] * len(head)
        w('| ' + ' | '.join(c) + ' |')


A = math.radians(2.5)


def world(p):
    x, y, z = p
    return (2.245 + ((x - 15) * math.cos(A) + (z - 196) * math.sin(A)) / 1000, y / 1000, 2.114 + (-(x - 15) * math.sin(A) + (z - 196) * math.cos(A)) / 1000)


# ------------------------------------------------------------------ head of the brief
w('# Allosaurus fragilis: brief for sculptor and rigger')
w('Checked pack, 28 December 2026. One real animal: USNM 4734 (National Museum of Natural History, Washington), dug out in 1883 and 1884 at Felch Quarry 1, Garden Park, Colorado; the neotype of the species; nearly grown, sex unknown. Everything here is also in `evidence.json` (same folder) with source and reason, the long tables and outlines only there: start with `recommendation`; names in `code letters` without an ending are its blocks. Of %d numbers and outlines %d held, %d were corrected, %d turned down; %d more could not be checked. For the training model of the main project read `MODEL_COMPARISON.md`.' % (N['checked'], N['confirmed'], N['corrected'], N['rejected'], N['could_not_check']))
w('**Labels.** measured (m) = a paper, its data or a scan gives it, or it was measured on a figure with a scale. estimated (e) = scaled, computed, or read off a drawing. chosen (c) = nothing settles it; the range is what can be defended. Words like (G20) are source keys, list in section 14; "own" = computed from the tables of this pack.')
w('**World axes.** Metres; x forward, 0 under the hip joints; y to the animal\'s left; z up, ground at 0. Tables give the LEFT side, the right side has -y. C1 to C9 neck, B1 to B14 back, S1 to S5 hips, Ca1 to Ca48 tail. Toes and fingers count from the inner side: I is the first toe and the thumb. Pose of all tables: standing alert, mouth shut.')
w('**What is real.** Of this animal: skull without the front of the lower jaw, most of neck and back, hips, both legs, shoulder blades, right hand (G20). From other animals of the species, scaled: front of the lower jaw (USNM 8335 and V2315 of the same quarry, DINO 2560), ribs and most of the tail (Cleveland-Lloyd quarry, USNM 8367), claws of toes II to IV (M76). From the sister species A. jimmadseni: outline of the flesh in side view (drawing of MOR 693 x 1.038, CL20), eye ring, skin (H22). No skin of A. fragilis is known.')
w('**First pictures:** `figures/checked_animal_three_views.png` (side, top, front, drawn from the tables alone), `figures/checked_face_map.png`, `figures/checked_feet_and_hands.png`. They are private references and are never published.')
w('**Order of work.** `joints` and `spine_centres`; `body_stations`, `neck`, `limb_slices`; `bony_points` and `placed_outlines_side` (no skin inside them); head on the neck joint; feet and hands; `muscle_forms`, `folds`; `skin_map`, colours; limits, walk, poses. Do not use `head.json`, `skeleton.json`, `surface.json`, `movement.json`, `individual.json`: first versions with superseded numbers.')

# ------------------------------------------------------------------ 1
w('## 1. What the check changed')
tab(['part', 'first version', 'now', 'why (source)'], [
    ['weight; tail; one leg', '1,280 to 1,320; 350 to 387; 97 kg', '1,230 (1,000 to 1,700); 356; 118 kg', 'the part of the thighs inside the trunk had been weighed twice (own)'],
    ['centre of mass ahead of the hips', '0.054 and 0.092 m', '0.084 m (0 to 0.31)', 'same reason; balance text and all six poses redone (own)'],
    ['thigh bone: girth and weight from it', '275 mm, 1,036 kg', '300 mm (291 to 312), 1,208 to 1,466 kg', 'the lengths in Madsen\'s table run along the outer curve and had been taken as straight (M76 Table 5)'],
    ['thigh bone: length', '770 mm (750 to 795)', '770 mm (750 to 805)', 'the 850 mm printed by Gilmore run along the curve or are a slip: his own plate 13 gives 779 to 806 (G20), a later measurement 753 (PC16)'],
    ['shoulder blade; upper arm', 'slopes 45 degrees; 75 from the blade', '30 (15 to 60), chosen; 60 from the blade', 'skeletons found in place have 21 (15 to 27) (SR15); seven bony points moved'],
    ['face map', 'crest 6, eye 5, ear 24 mm too low, mouth corner at x 300', 'drawn anew; corner at x 262', 'the map did not agree with the head tables (own)'],
    ['eyeball', '60 mm in one table, 55 in another', '55 mm (46 to 66)', 'ring of bone plates 47 mm across, divided by 0.86 (CL20)'],
    ['height of the crest, 39 mm', '"Madsen plate 3"', 'Gilmore plate 3 fig. 2', 'the photograph shows this very animal (G20)'],
    ['tooth bases', 'neighbours overlapped by up to 1.8 mm', 'maxillary teeth 3 to 10: 15 to 17 mm; lower 1 and 2: 8.3 and 10.5', 'the places are measured, the sizes scaled: the sizes gave way (own)'],
    ['sole', 'a track x 1.18 laid under the foot', 'pads under the joints, 426 x 335 mm', 'toe III of that track lay 40 to 50 mm too far forward (R17, own)'],
    ['first toe, claw tip above the ground', '90 to 120 mm', '48 mm bone, 40 with horn (40 to 120)', 'follows from the joints (own)'],
    ['ankle bone', '125 x 155 x 88 mm', 'over 115 high, over 132 wide, 90 deep', 'one line too low in the table: USNM 7336 (G20 p. 73)'],
    ['first toe; thumb claw', 'taken as left', 'both from the RIGHT side', 'footnote p. 75, caption p. 150 (G20)'],
    ['plates 6, 11, 12, 14 of Gilmore', 'bones of this animal', 'bones at Yale; plate 7 figs 1, 2 = AMNH 324', 'captions (G20)'],
    ['tail in the volume model of MOR 693 ("Big Al")', 'middle 1.93 m behind the hips', '1.294 m', 'misprint in one table, the other tables agree on 1.29 (B09)'],
    ['centre of mass 2.72 m behind the snout', 'of the whole animal', 'of the body WITHOUT legs', 'text of the paper (S19)'],
    ['arm out from the body', 'right 45, left 47 degrees', 'left 45, right 47', 'exchanged (L24)'],
    ['tip of the snout above the ground', '1.98 m', '1.99 m', 'formula of the head frame, joint table and first pose now agree (own)'],
    ['outlines of hip blade, ribs 1 and 9', 'printed letters inside the edge', 'cleaned', 'plates 39, 40, 46 (M76)'],
    ['added by the check', '-', '`muscle_forms`, `breathing`, `feet_on_the_ground`, claw tips with horn, rule for the sections', 'a sculptor and a rigger need them'],
])

# ------------------------------------------------------------------ 2
w('## 2. Size')
PCQ = {r['quantity']: r for r in R['project_comparison']['rows']}; Rg = lambda q, add=0: '%.2f to %.2f' % tuple(add + v for v in PCQ[q]['range'])
SZ = [
    ('thigh bone, straight; sets the scale', '0.770 m', '0.750 to 0.805', 'e, G20, PC16'),
    ('shin bone; calf bone; middle foot bone III', '0.690; 0.623; 0.327 m', '', 'm, G20'),
    ('upper arm bone; ulna; radius', '0.310; 0.263; 0.222 m', '', 'm, G20'),
    ('skull, front tip to quadrate', '0.677 m', '0.650 to 0.700', 'e, G20'),
    ('whole length, straight', '%.3f m' % (J['snout_tip_bone'][0] - J['tail_tip'][0]), '6.88 to 8.04', 'e, own'),
    ('along the backbone', '7.88 m: skull 0.637, neck 0.836, back 1.255, hips 0.536, tail 4.62', '', 'e, G20, M76'),
    ('tail: length of its bones (tip of skin 24 mm behind them); vertebrae', '4.62 m; 48', '3.7 to 4.85; 45 to 51', 'c, M76'),
    ('hip joints: height; distance apart', '1.703; 0.240 m', '1.63 to 1.79; 0.22 to 0.27', 'e; m, G20 pl. 10'),
    ('back over the hips', '2.086 m', '2.01 to 2.19', 'e, G20'),
    ('highest places: neck behind the head; crest', '2.27; 2.25 m', '1.95 to 2.55', 'c, S13'),
    ('snout tip; eye, above the ground', '1.99; 2.16 m', 'head 1.8 to 2.4', 'c, S13'),
    ('shoulder joints: ahead of the hips; height; apart', '1.310; 1.423; 0.370 m', '; '.join((Rg('shoulder joint ahead of the hip joints'), Rg('shoulder joint against the hip joints, up', 1.703), Rg('distance between the shoulder joints'))), 'e, G20'),
    ('trunk: depth at x 0.40; width at x 0.76', '1.086; 0.624 m', '1.05 to 1.13; 0.54 to 0.76', 'e, CL20, M76'),
    ('width over the thighs; of the body at the hips without thighs', '0.682; 0.50 m', '0.60 to 0.80; 0.46 to 0.58', 'e, G20'),
    ('neck, deep x wide: base; middle; behind the head', '0.521 x 0.38; 0.537 x 0.296; 0.425 x 0.27 m', '10 percent', 'e, widths c'),
    ('tail, deep x wide, at x -0.52; -1.20; -2.05', '0.811 x 0.370; 0.488 x 0.305; 0.369 x 0.248 m', '8; 15 percent', 'e, M76'),
    ('the same at x -3.00; -4.00', '0.222 x 0.148; 0.148 x 0.084 m', '10; 20 percent', 'e, M76'),
    ('feet, distance of the two toe III lines, standing', '0.38 m', '0.24 to 0.50', 'c'),
    ('weight; volume', '1,230 kg; 1.316 m3', '1,000 to 1,700; 1.25 to 1.45', 'e, own, B09, D25'),
    ('centre of mass: ahead of; below the hip joints', '0.084; 0.139 m', '0 to 0.31; 0.10 to 0.26', 'e, own, B09, D25'),
]
tab(['what', 'use', 'range', 'label, source'], SZ, 2)
M = R['masses']
w('- **Weight of the parts** (e, `masses`): ' + ', '.join('%s %s' % (n, k) for n, k in [('head', '42'), ('neck', '85'), ('chest and belly', '352'), ('hip part', '145'), ('tail', '356 (29 percent; published models 19 to 21)'), ('each thigh', '79'), ('each shank', '27.5'), ('each metatarsus', '7.5'), ('toes of a foot', '4.1'), ('each arm', '5.7 kg')]) + '. Densities 990 head, 930 neck, 740 chest and belly, 1,060 kg/m3 the rest (S19). Turning inertia 171 along, 1,937 across, 1,810 kg m2 upright.')
w('- **Another size**: multiply lengths by the STRAIGHT thigh bone / 0.770 m, angles and scales of the skin stay. The largest printed thigh bone has 0.985 m (m, AMNH 290, PC16); if it was taken along the curve like others, 0.89 to 0.94 straight (e).')

# ------------------------------------------------------------------ 3
w('## 3. Head and face')
w('**Head axes.** mm; x forward along the upper tooth row, y left, z up; 0 = middle between the two jaw joints. World: x = 2.245 + ((hx - 15) cos a + (hz - 196) sin a)/1000, y = hy/1000, z = 2.114 + (-(hx - 15) sin a + (hz - 196) cos a)/1000, a = 2.5 degrees snout-down (0 to 10 alert, 8 walking).')
LM = [('neck joint, ball of the skull', (15, 0, 196), 'e'), ('jaw joint, middle of the left one', (0, 105, 0), 'e'), ('tip of the snout, bone', (652, 0, 100), 'e'), ('front of the lower jaw, bone', (629, 0, 50), 'e'), ('nostril, middle', (608, 26, 169), 'e'), ('front slope of the crest begins', (340, 64, 295), 'e'),
      ('crest, highest point of the bone', (200, 97, 333), 'e'), ('crest, highest point of the horn', (199, 98, 341), 'c'), ('eyeball, middle', (162, 78, 251), 'e'), ('opening of the lids, middle', (164, 105, 250), 'c'), ('corner behind the eye (postorbital)', (140, 107, 304), 'e'), ('rear crest of the roof', (65, 0, 338), 'e'),
      ('ear, middle', (-10, 127, 150), 'e'), ('widest place of the cheek bone', (40, 150, 16), 'e'), ('corner of the mouth', (262, 104, 64), 'c'), ('last upper tooth', (288.5, 84.4, 88), 'm'), ('longest tooth, tip', (485.4, 62.3, 17), 'e'), ('lowest place of the lower jaw, bone', (185, 114, -94), 'e')]
tab(['place', 'head x, y, z', 'world x, y, z', ''], [[n, ', '.join(g(v, 1) for v in p), f3(world(p)), l] for n, p, l in LM], 3)
SS = H['section_summary']; col = {c: i for i, c in enumerate(SS['columns'])}
rows = []
for r in SS['rows']:
    q = lambda n: r[col[n]]
    rows.append([q('x'), g(q('top_midline_skin'), 0), '%s, %s' % (g(q('roof_edge_bone_yz')[0], 0), g(q('roof_edge_skin_z'), 0)), '%s at %s' % (g(q('widest_skin_y'), 0), g(q('widest_bone_yz')[1], 0)), g(q('edge_of_upper_jaw_or_cheek_bone_z'), 0), '-' if q('jaw_skin_half_width') is None else g(q('jaw_skin_half_width'), 0), g(q('jaw_skin_lower_edge_z'), 0)])
w('**Upright cuts of the head with skin** (e, skin c; G20 pl. 3, 4, M76, V8335; `head.section_summary`; closed outlines in `head.sections_skin_upper`, `sections_skin_lower_jaw`, ready grid in `skin_grid`; bone in `sections_bone`; mm; roof edge: y on the bone, z with skin; the bone lies 4 to 7 mm deeper on roof and sides, 5 to 15 under the jaw; the width of the jaw contains the lower lip):')
tab(['x', 'roof middle z', 'roof edge y, z', 'half width at z', 'tooth or cheek edge z', 'jaw half width', 'jaw lower edge z'], rows, 2)
T = R['teeth']
w('**Teeth, left side** (`teeth`): 5 + 17 above (counted on this animal), 16 below (c, 14 to 17). Columns in mm and degrees: x, y, z where the tooth leaves the bone; base length x width; length out of the bone now, of the full grown one; lean backward. Places of the 17 maxillary teeth measured (G20 Fig. 12), all sizes from other animals (V8335, LEI23, HX15), which teeth are short: chosen.')
tr = [[r[0], ', '.join(g(v, 1) for v in r[1:4]), '%s x %s' % (g(r[4], 1), g(r[5], 1)), '%s of %s' % (g(r[8], 0), g(r[6], 0)), g(r[11], 0)] for r in T['upper_left'] + T['lower_left']]
tab(['tooth', 'x, y, z', 'base', 'out', 'leans back'], tr, 3)
for s in [
    '**Teeth, form** (m): front edge evenly curved backward, rear edge almost straight; premaxillary teeth D-shaped with the flat side inward, maxillary ones lens-shaped; 10 saw teeth per 5 mm on both edges. Use another pattern of short teeth on the right side. Shut, the lower row stands 10 to 17 mm further in, the lower jaw ends 23 mm behind the upper one (V8335, LEI23, CL20).',
    '**Outline** (e): from the side a long wedge. The nose rises by 14.5 degrees, not 32; in front of the crests the roof is nearly level, behind them it drops by 38 mm. From above: 120 mm of bone at the end of the premaxilla, 172 at the last teeth, 262 behind the eyes, 300 at the cheeks (269 to 308); with skin 132, 184, 204 over the crests, 314 (G20 pl. 3, 4).',
    '**Crest in front of the eye**: a low three-cornered blade, highest right in front of the eye, steep behind, long gentle slope in front; bone 38 mm above the roof (33 to 45; e, G20 pl. 3), 46 with horn (c); high part 90 mm long, 165 with the slope; leans outward 11 to 20 degrees. Horn 3 mm on the sides, 8 at the edge (4 to 20; c, BR17), upright ribs 3.4 mm apart as on the bone (m, G20 Fig. 8).',
    '**Nose rims**: thick blunt edges from the crest to x 540, 18 mm wide, hanging 6 to 10 mm over the side of the snout; 7 to 9 low lumps, 10 to 18 mm long and 3 to 6 high, between x 320 and 450; a trough of 4 to 8 mm in the skin between left and right (e, M76, CL20). No thin raised crest along the nose, no knob behind the eye: those belong to other species.',
    '**Hollows**: only one soft hollow of 8 mm (5 to 14) before the eye, x 249 to 430, z 140 to 279, edges blending over 15 to 20 mm; 5 to 8 mm below the eye. The holes of the skull never show as pits (c).',
    '**Eye**: ball 55 mm (46 to 66; e), only 38 x 30 mm open (c), in the UPPER THIRD of the socket, right behind the steep edge of the crest; looks 72 degrees outward and 4 up (e); iris 32 mm fills the opening, pupil round, 12 mm (c). Upper lid 10, lower 14 mm broad, three folds each; brow of 6 to 7 thick scales above it.',
    '**Nostril** 28 x 13 mm, rising backward by 30 degrees, low and in front, rim 3 mm (place e, W01; size c). **Ear** 22 high x 16 wide, 8 deep, behind the upper part of the quadrate, no flap (place e, size c).',
    '**Mouth line, shut** (c; x:z): 656:59, 600:59, 540:53, 500:46, 470:44, 420:48, 370:61, 320:74, 300:77, 275:71, corner 262:64. No tooth shows. Upper lip leaves the face 12 mm above the tooth edge, hangs 25 to 27 mm below it in the middle, 7 to 10 in front; 10 mm thick at the root, 5 at the edge. The lower lip stands 10 to 14 mm outside the jaw bone; between them a pocket about 35 mm deep takes the tips of the upper teeth. Lips have no muscles and never curl. Defensible too: no lips, teeth always visible (CA17).',
    '**Inside**: gums hide the first 8 mm of the teeth (5 to 12); with the mouth open the longest upper teeth show 18 to 35 mm past the lip. Tongue flat, tied down, round tip 45 mm behind the front teeth, 52 mm wide at x 520, 84 at x 400 (LI18; c). About 12 low cross ridges on the palate.',
    '**Lower jaw**: 630 mm in front of its joint (e), 51 behind it (m, G20 Fig. 15); even depth of about 60 mm from x 595 to 480 (`head.lower_jaw_front_bone`). It turns about the line through (2.221, +-0.105, 1.919). Gap between the front teeth 110, 219, 305, 431, 582 mm at 10, 20, 28, 40, 55 degrees. Strong bite up to 28 to 32, muscles tear at 79 to 92 (m, MOR 693, L15), limit for poses 55 (c). The corner of the mouth stays; a fold of skin 40 to 60 mm high stretches behind it at 25 degrees.',
    '**Cheek and throat** (c): flat to 6 mm hollow between cheek bone and lower jaw, jaw muscles swell 8 to 14 mm behind the eye; loose skin hangs 10 to 20 mm below the bone behind the middle of the jaw. No pouch.',
    '**Fields of horn, rim, brow, patch before the eye, lips, dark band**: polygons in `face_map_left_side`. **Least certain**: lips and skin, cheeks +-8 mm a side, length +-20, crest 328 to 340 mm high, front of the lower jaw.',
]: w('- ' + s)

# ------------------------------------------------------------------ 4
w('## 4. Neck, trunk and tail')
w('**Upright cuts of trunk and tail** (`body_stations`, e; G20, M76, CL20 Fig. 3E, B09, D25; with skin, WITHOUT neck, thighs and arms; +-0.04 m in height, half width of the chest 0.27 to 0.38, tail +-15 percent):')
B = R['body_stations']['rows']
tab(['x', 'top', 'bottom', 'half width at z'], [[g(r[0]), '%.3f' % r[1], '%.3f' % r[2], '%.3f at %.2f' % (r[3], r[4])] for r in B], 3)
w('**Slices of the neck, SQUARE TO ITS AXIS** through the middle of each vertebra (`neck`, e, widths c; G20, CL20 Fig. 3E, S13; above and below = distance of the skin from the middle; the same neck cut upright: `neck.same_neck_cut_upright`):')
tab(['at', 'middle x, z', 'slope', 'above', 'below', 'half width'], [[r[0], '%.3f, %.3f' % (r[1], r[2]), g(r[3], 1), '%.3f' % r[4], '%.3f' % r[5], '%.3f' % r[6]] for r in R['neck']['rows']], 2)
sp = R['spine_centres']['rows']
for s in [
    '**Form of a cut** (c): |y / half width|^2.25 + |u|^2.25 = 1, u = (z - widest place) / (top - widest place) above it, the same with the bottom below it. Exponent 2.0 to 2.4 is defensible. In the uppermost quarter between x -2.4 and 1.5 take half width x (1 - 0.28 ((u - 0.55) / 0.45)^1.5) for u above 0.55: the spines carry a blunt ridge 40 to 50 mm wide.',
    '**Shape**: a deep narrow body, 1.086 deep and 0.624 wide, never a barrel. The back is nearly level from x 0.6 to -0.3. The belly line is deepest at the pubic boot (x 0.40, z 0.996): a keel 185 mm wide over the bone between x 0.06 and 0.44, between the thighs. Behind it the under side rises to the tail.',
    '**Neck into chest**: the under side climbs 37 to 51 degrees between x 1.33 and 1.50 and only 28 ahead of it. Round this corner over 0.10 to 0.15 m and close the wedge between the slice of C9 and the cut at x 1.497 with a straight loft. Ahead of x 2.15 the head tables count.',
    '**Test of the finished mesh**: closed volume 1.25 to 1.45 m3; centre of mass (densities of section 2) 0.02 to 0.15 m ahead of the base of toe III; the drawn body has 0.032.',
]: w('- ' + s)
sl = lambda a, b: ', '.join('%s %.2f:%.2f' % (r[0], r[1], r[2]) for r in sp[a:b])
w('- **Middles of the vertebrae** (e, from measured lengths, G20 p. 43 to 46, M76 pl. 12 to 36; x:z at y = 0): ' + sl(0, 28) + '.')
w('- Tail: ' + ', '.join('%s %.2f:%.2f' % (r[0], r[1], r[2]) for r in sp[28:] if int(r[0][2:]) in (1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31, 33, 35, 37, 39, 41, 43, 45, 47, 48)) + ' (all, with slope and spacing: `spine_centres`).')
BP = R['bony_points']['points']
tip = [(p['name'].replace('tip of the spine of ', ''), p['position']) for p in BP if p['name'].startswith('tip of the spine')]
chv = [(p['name'].replace('lower end of the chevron behind ', ''), p['position']) for p in BP if 'chevron' in p['name']]
w('**Bones that shape the skin** (`bony_points`, 102 places; G20, M76, CL20 Fig. 3E; all lie inside the skin, do not smooth it below them):')
w('- **Tips of the spines** (e, x:z): ' + ', '.join('%s %.2f:%.2f' % (n, p[0], p[2]) for n, p in tip) + '.')
w('- **Lower ends of the chevrons** (e): ' + ', '.join('%s %.2f:%.2f' % (n, p[0], p[2]) for n, p in chv) + '. **Belly ribs**, middle line (e): ' + ', '.join('%.2f:%.2f' % (p['position'][0], p['position'][2]) for p in BP if p['name'].startswith('belly ribs')) + '.')
rb = {}
for p in BP:
    if p['name'].startswith('rib '):
        k, q = p['name'].split(', '); rb.setdefault(k[4:], {})[q] = p['position']
w('- **Ribs** (e, M76 pl. 39, 40; widest place x, y, z / lower end): ' + '; '.join('%s %s / %s' % (k, f3(v['widest place'], 2), f3(v['lower end'], 2)) for k, v in rb.items()) + ' (centre lines in `ribs`).')
oth = [p for p in BP if not any(p['name'].startswith(t) for t in ('tip of the spine', 'lower end of the chev', 'belly ribs', 'rib '))]
tab(['bone', 'x, y, z', ''], [[p['name'].replace(' (tip of the acromion)', ', acromion').replace(', middle of its edge', '').replace('front edge of the shoulder girdle', 'front edge of the blade'), f3(p['position']), lab(p['status'])] for p in oth], 3)
MF = R['muscle_forms']['rows']
w('**Muscles and furrows that show through the skin** (`muscle_forms`, all c, lines of points on the skin only there; mm: half width at its widest, height; take 60 to 130 percent):')
nm = {'hip_blade_rim': 'rim of the hip blade', 'thigh_front': 'thigh, front', 'thigh_middle': 'thigh, middle', 'thigh_rear': 'thigh, rear', 'furrow_thigh_middle_rear': 'furrow between the last two', 'tail_to_thigh': 'tail to thigh, the largest muscle', 'tail_upper_band': 'band beside the tail spines', 'furrow_tail_side': 'furrow along the side of the tail', 'heel_tendon': 'heel tendon', 'shin_front': 'front of the shin', 'knee_tendon': 'knee tendon and shin crest', 'shoulder_cap': 'shoulder cap', 'upper_arm_rear': 'upper arm, rear', 'upper_arm_front': 'upper arm, front', 'forearm_outer': 'forearm, outside', 'shoulder_blade': 'shoulder blade', 'neck_upper_band': 'neck, upper band', 'neck_side_band': 'neck, side band', 'belly_rib_edge': 'edge of the ribs above the belly', 'pubic_boot': 'pubic boot, keel'}
mr = []
for m in MF:
    if m['name'].startswith('rib_') and m['name'] != 'rib_6': continue
    n = 'ribs 6 to 12, faint' if m['name'] == 'rib_6' else nm.get(m['name'], m['name'].replace('_', ' '))
    e = m['line'][0]; z = m['line'][-1]
    pk = min(m['rise']) if min(m['rise']) < 0 else max(m['rise'])
    fmt = lambda p: '(%s)' % ', '.join('%.2f' % (v / 1000) for v in p)
    mr.append([n, 'to the next' if n.startswith('ribs') else fmt(e) + ' to ' + fmt(z), '%s; %s' % (g(max(m['half']), 0), g(pk, 1))])
tab(['form', 'from - to', 'half; height'], mr, 3)

# ------------------------------------------------------------------ 5
w('## 5. Limbs')
w('**Joint centres** (`joints`, e, elbow, wrist and fingers c; G20, M76, PC16; also the middle ones of head and tail):')
nice = lambda k: k.replace('_L', '').replace('_bone', '').replace('toe_', 'toe ').replace('finger_', 'finger ').replace('_', ' ')
pts = [(nice(k), v) for k, v in J.items() if not k.endswith('_R') and k not in ('jaw_L', 'hips_middle', 'jaw')]
tab(['joint', 'x, y, z'], [[a, f3(b)] for a, b in pts], 4)
for s in [
    '**From joint to joint** (e, from measured bones): hip to knee 0.670 (0.655 to 0.695), knee to ankle 0.737 (0.715 to 0.750), ankle to base of toe III 0.365 (0.350 to 0.375), shoulder to elbow 0.272 (0.262 to 0.282), elbow to wrist 0.248 m (0.238 to 0.258). These are NOT the lengths of the bones (0.770, 0.690, 0.327, 0.310, 0.222): the joints turn inside the bone ends.',
    '**Digits, mm from joint to joint, claw bone last** (e, bones m: G20, M76): toe I 68, 62; II 126, 78, 109; III 118, 91, 66, 106; IV 82, 57, 43, 35, 82; wrist to finger bases 72, 125, 113; finger I 121, 128; II 95, 88, 98; III 46, 36, 46, 69.',
    '**The thigh bone does not follow the line hip to knee**: half way down its shaft lies 60 to 70 mm OUTSIDE that line and bows forward 20 to 30 mm (M76 pl. 50). There is no kneecap bone. Fill the bends of knee, ankle, elbow and wrist with a ball of the mean radius of the slices there.',
]: w('- ' + s)
w('**Slices square to the line between the joints** (`limb_slices`, e; CL20 Fig. 3E, D25, G20, M76; share of the way down; distance of the skin from the line in m; ellipse-like, exponent 2.1, each quarter with its own radii; thigh and calf +15 / -10 percent, the rest +-10):')
lr = []
for k in ('thigh', 'shank', 'metatarsus', 'upper_arm', 'forearm'):
    for r in R['limb_slices'][k]['rows']: lr.append(['%s %s' % (k.replace('_', ' '), g(r[0])), f3(r[1:4]), '%.3f' % r[4], '%.3f' % r[5], '%.3f' % r[6], '%.3f' % r[7]])
tab(['part, share', 'middle x, y, z', 'front', 'rear', 'inner', 'outer'], lr, 2)

# ------------------------------------------------------------------ 6
w('## 6. Feet and hands')
FG = R['feet_on_the_ground']
w('**Pads of the left foot** (`feet_on_the_ground`, e: sizes of the type track of Megalosauripus, measured, R17, x 1.18; places under the joints; polygons there):')
tab(['pad', 'middle x, y', 'length x width mm'], [['%s, under %s' % (r[0].replace('_', ' '), nice(r[1])), '%.3f, %.3f' % (r[2], r[3]), '%s x %s' % (r[4], r[5])] for r in FG['pads']['rows']], 3)
TF = R['toes_and_fingers_flesh']
tl = lambda q, h: '; '.join('%s: %s' % (k, ', '.join('%s/%s' % (g(1000 * r['half_width'], 1), g(1000 * r[h], 0)) for r in q[k])) for k in ('I', 'II', 'III', 'IV') if k in q)
for s in [
    '**Sole** 426 long x 335 mm wide with the claws lifted (x -0.031 to 0.395, y 0.024 to 0.359; e). Heel = hindmost pad of toe IV, 45 mm of soft tissue under the bone, the others 28 to 38 (c). The bases of toes II and III stay 10 to 25 mm above the ground: a hollow, no pad. Creases between pads 6 to 10 mm deep, under the middle of the toe bones. The first toe hangs free, its claw tip 40 mm up with horn.',
    '**Flesh at the joints of the toes**, half width / height above the joint in mm, base to claw tip (e): ' + tl(TF['toes'], 'above') + '.',
    '**Flesh at the joints of the fingers**, half width / half height in mm (e): ' + tl(TF['fingers'], 'half_height') + '. Hand 125 mm wide over the knuckles (115 to 140). Three fingers, no fourth, no web, no pads.',
]: w('- ' + s)
hc = R['hands']['claws']; cl = []
for k in ('I', 'II', 'III'): c = hc[k]; cl.append(['finger ' + k, '%s; %s' % (c['bone_joint_to_tip'], c['bone_outer_curve']), '%s; %s' % (c['living_joint_to_tip'], c['living_outer_curve']), f3(c['tip_with_horn_xyz_m']), '%s; %s; %s' % (c['depth_at_root_with_horn'], c['depth_middle_with_horn'], c['width_middle'])])
for r in FG['claws_with_horn']['rows']: cl.append(['toe ' + r[0], '%s; -' % r[1], '%s; %s' % (r[2], r[3]), f3(r[4]), 'broad, flat below'])
w('**Claws** (mm; bone m for the thumb and lengths of fingers II and III, G20, CS20, the rest e; horn c):')
tab(['claw', 'bone: straight; curve', 'with horn: straight; curve', 'tip with horn x, y, z (m)', 'deep at root; middle; wide'], cl)
w('- **Hand claws**: sharp, pointed oval in section, a groove 3 to 4 mm wide on each side, skin fold over the root. **Toe claws**: blunt (tip radius 6 to 9 mm), low curve, scratched, tips of II to IV touch the ground lightly. The thumb claw is by far the largest and stands apart. **Palms face each other**, fingers half bent. Straight lengths start in the hollow of the joint face, 3 to 10 mm ahead of the turning point.')

# ------------------------------------------------------------------ 7
w('## 7. Skin')
for s in [
    '**Basis**: 143 scales on the side of the chest of a young A. jimmadseni, 1.7 mm across (m, H22 Fig. 8G), x 1.75 for growth (e, E25) = 3.0 mm on this animal (1.7 to 4). Ankle, metatarsus and the under side of the tail after Concavenator x 1.17, belly after Albertosaurus, soles after tracks and Tarbosaurus (H22 Fig. 9, 11, 12), lips after monitor lizards; the bands under the neck and the tail plates are known only second-hand; the rest is chosen. Column c/e: how well each place is founded. "Pebbles" = rounded, 5 to 7 blunt corners, low domes, no overlap, no rows, 1.36 times as long as wide, long axis along the fine wrinkles.',
    '**Pattern** (e): sizes in one place differ by 25 percent; one scale in 30 is an oval 1.6 to 2.4 times as long, without a ring. Lines between scales 0.2 x their diameter wide, 0.1 deep; relief 0.09 x the diameter, up to 1 mm on foot plates. Regions blend over 80 to 150 mm; clear borders only at crest horn, lips, plates under neck and tail, foot plates.',
    '**Resolution**: 11.5 m2 of skin carry about 1.15 million scales. One 4096 image has pixels of 1 mm, too coarse: paint wrinkles and groups into it and lay the scales in a second fine image that repeats (tile: outline `skin_scales_allosaurus_side_of_chest` x 1.75). Never enlarge the scales instead.',
]: w('- ' + s)
FORM = ['flat, 5 to 7 sides; 2 rows of 5 to 6 above the lip', '28 upright plates a side, 11 x 8', '30 a side, 10 x 7.5, not in line with the upper', 'flat, tight', 'one row of hard lumps 12 x 8', 'no scales: horn, ribs 3.4 apart', '2 rows of 6 to 7 thick humps', 'pebbles, sunken field', 'beads in rings, 1.6 at the rim', 'pebbles', 'minute, nearly round', 'flat, irregular', 'loose beads in lengthwise pleats', 'flat to low domes', 'beads in rings', 'domed, slightly pointed backward', 'pebbles', 'cross bands 4.5 long x 90 wide', 'domed, humped ovals of 9 among them, no row', 'pebbles', 'pebbles', 'pebbles', 'pebbles, the measured pattern', 'pebbles', 'small, tight, round to oval; no plates', 'fine beads', 'fine beads, set apart', 'pebbles', 'pebbles', '40 to 60 thick domes', 'low domes in loose rings', 'one row of cross plates 6 x 14 to 22 a finger', 'round pebbles, no pads', 'pebbles', 'fine pebbles', 'thick domes', 'low domes, nearly in rows down the leg', 'pebbles', 'mixed: 7 to 10, 3.5 to 4.7, 1.4 to 2.5', '2 to 3 uneven rows of plates 13 x 16 wide', '1 to 2 rows of plates 10 to 16 x 7 to 18', 'net of round scales', 'one row of cross plates a toe, 12 long; 30 to 45 wide on III, 24 to 34 on II and IV, 18 on I', '2 to 3 rows, smaller below', 'tight net of beads', 'pebbles', 'pebbles, beginning rows', 'oblong, in rows, slightly keeled', 'domed, longer toward the tip', 'cross plates 15 to 20 x 60 to 110, near the end 6 to 9 x 9 to 18', 'beads round a slit 100 long']
SM = R['skin_map'] if isinstance(R['skin_map'], list) else R['skin_map']['rows']
assert len(FORM) == len(SM) == 51
tab(['region', 'mm (range)', 'form', ''], [[r['region'], '-' if r['basement_typical_mm'] is None else '%s (%s to %s)' % (g(r['basement_typical_mm'], 1), g(r['basement_range_mm'][0], 1), g(r['basement_range_mm'][1], 1)), FORM[i], lab(r['status'])] for i, r in enumerate(SM)], 3)
FL = R['folds']['list']
w('**Folds** (`folds`, all c, after rhinoceros, crocodile and monitor; length x depth x width of the hollow in mm; number): rounded ridges with narrow round hollows, never a V cut, fading out over 30 to 60 mm; scales run through them.')
rg = lambda v: '%s to %s' % (g(v[0], 0), g(v[1], 0)) if isinstance(v, list) else g(v, 0)
fn = {'inside of the elbow': 'inside of the elbow', 'nape, on the inside of the bend at the neck base': 'nape at the neck base', 'under the head, on the inside of the second bend': 'under the back of the head', 'lengthwise pleats of the throat': 'pleats of the throat, lengthwise', 'joints of toes and fingers, on top': 'toe and finger joints, on top'}
tab(['fold', 'size', 'no.'], [[fn.get(f['name'], f['name']), '%s x %s x %s' % (f['length_mm'], rg(f['depth_mm']), rg(f['width_of_the_hollow_mm'])), f['count']] for f in FL], 3)
w('- **Fine wrinkles** (c): a net 4 to 8 mm apart and 0.3 to 0.5 mm deep, running down and back on the flank, parting and joining every 90 to 170 mm. **Feathers**: none (c; every known patch of Allosaurus skin is scaly, H22; a thin row of bristles on the nape cannot be excluded).')
w('- **Old injuries of this animal** (bones m: G20 Fig. 48 and pl. 5; skin e or c): a long low lump on the OUTER side of the LEFT shin, 150 x 60 mm, 17 high (12 to 25), 100 to 240 mm above the lower end of the ankle bones, smooth stretched skin; a blurred swelling of 6 mm (3 to 10) over the upper half of the LEFT shoulder blade, 330 x 200 mm, leave it out if in doubt. No other scars. No ribs as bars.')

# ------------------------------------------------------------------ 8
w('## 8. Colours, horn, gloss')
w('All chosen: no colour of Allosaurus is known. Plan: a stalking hunter of dry open river land, straw yellow with dark broken bars, cream below, dark legs, ringed tail, dark band through the eye. sRGB of clean dry skin (`colours_table`); lines between scales 0.72 x the colour, single scales +-6 percent.')
short = {'ridge of neck, back and tail root, 60 to 90 mm to each side of the midline': 'ridge, 60 to 90 mm to each side', 'upper fifth of trunk, neck and tail base between the bars': 'upper fifth between the bars', 'sides between the bars, the main colour of the animal': 'sides, the main colour', 'belly, chest below the arms, under side of the tail base': 'belly, under the tail base', 'middle of the wider bars, a little lighter than their edges': 'middle of the wide bars', 'lower ends of the bars where they break up into dots': 'lower ends of the bars', 'roof of the head between and behind the crests, nose top': 'roof of the head, nose top', 'band from the nostril over the lower half of the eye socket to the ear and on to the neck': 'band nostril, eye, ear, neck', 'thin skin over the hollow in front of the eye': 'hollow before the eye', 'horn of the crest in front of the eye, lower part and sides': 'crest, sides', 'worn free edge of the crest': 'crest, worn edge', 'large thick scales behind and above the eye': 'scales above the eye', 'dark upright bars on the lips, 7 on each side, 10 to 14 mm wide': '7 bars on the lips a side', 'smooth skin over the lump of the left shin': 'lump of the left shin', 'chin, throat and the cross bands under the neck': 'chin, throat, neck bands', 'sides of the snout and lower jaw': 'snout and lower jaw', 'dust on back, brow, feet and tail': 'dust on what faces up', 'back of the hand and fingers': 'back of the hand', 'palm and under side of the fingers': 'palm', 'dark bars on neck, trunk and tail': 'dark bars', 'cheek behind the eye below the band': 'cheek below the band', 'sides of the neck between the bars': 'sides of the neck', 'inner sides of legs and arms': 'inner sides of the limbs'}
CT = R['colours_table']['table']
tab(['colour', 'where'], [['`%s` %s' % (c['name'], c['hex']), short.get(c['region'], c['region'])] for c in CT], 4)
CP = R['colour_pattern']
bar = lambda b: '%s (%s deg, %s, %s%s%s)' % (b['place'], b['lean'], ('to h ' + g(b['ends_h'])) if not isinstance(b['ends_h'], str) else b['ends_h'].replace('runs down the outer thigh', 'down the thigh'), '/'.join(str(x) for x in b['width']), ', splits below h ' + g(b['fork']) if b['fork'] else '', ', gap h %s to %s' % (g(b['gap'][0]), g(b['gap'][1])) if b['gap'] else '')
for s in [
    '**Places on the body** (`body_coordinates`): n along the neck (0 back of the skull, 1 front of B1), t along the trunk (0 shoulder joints, 1 hip joints), a along the tail (0 hip joints, 1 tip), s along a limb part (0 upper joint, 1 lower), h height share (0 lower, 1 upper outline).',
    '**From below to above** (h): belly to 0.20, flank_low 0.30 to 0.40, flank 0.50 to 0.74, back 0.86 to 0.93, back_strip from 0.985; borders wander by 0.04. Limbs: leg_upper to s 0.55 of the thigh, leg_lower from s 0.25 of the shank, foot from the ankle down.',
    '**Bars, left** (place at the ridge; lean backward; where it fades; width in mm at h 0.9 / 0.6 / end): ' + '; '.join(bar(b) for b in CP['bars']['left']) + '.',
    '**Bars, right**: ' + '; '.join(bar(b) for b in CP['bars']['right']) + '. Left and right meet on the ridge at every second bar, elsewhere they miss each other by 40 to 90 mm. Edges are torn: each scale is dark or light, the share falls over 12 to 25 mm. Three short bars on the outer thigh (s 0.12, 0.26, 0.40), one on the upper arm (s 0.45); a pale ring of 22 mm above the wrist; here and there a spindle spot of 30 to 60 x 12 to 20 mm between two bars. Take the bars at 70 to 100 percent; without bars (sand yellow, dark legs) or dark brown with a pale belly is as defensible.',
    '**Tail**: 12 dark rings at a ' + ', '.join(g(x) for x in CP['tail_rings']['places_a']) + ', ' + '/'.join(str(x) for x in CP['tail_rings']['width_mm']) + ' mm wide, open below up to a 0.30, dark from a 0.94. **Head**: band 16 mm at the nostril, 34 at the eye, 42 at the ear, down the neck to n 0.18; roof and upper half of the crests dark, cheeks and throat pale.',
    '**Dirt**: pale dust on back, nose, brow, tail; dry mud to 0.12 m on toes and metatarsus, splashes to 0.45 m; fresh mud on soles. **Not**: rust red, olive green, rows of spots, sharp zebra stripes, blood on the mouth, bright throat.',
    '**Gloss** (c, `roughness`, 0 mirror, 1 matt): scales 0.58, folds 0.8, plates of neck and tail 0.48, foot plates 0.5, soles 0.75, crest 0.42 and 0.3 at its worn edge, hand claws 0.32 (tips 0.24), toe claws 0.52, lips 0.48, gums 0.18, mouth 0.22, tongue 0.32, teeth 0.2, eye 0.05, lid rim 0.33. No metal. Light shines through only at the tips of the hand claws and the worn edge of the crest.',
    '**Horn and eye** (c, `horn_lips_eyes`): crest nearly black with amber patches of 5 to 25 mm on the worn edge, chips of 3 to 8 mm, left and right not alike; hand claws dark, last fifth lighter; toe claws grey brown, tips pale and scratched; teeth cream, lowest fifth stained; iris yellow with a dark rim and 60 to 80 fine spokes.',
]: w('- ' + s)

# ------------------------------------------------------------------ 9
w('## 9. Posture, limits and rig')
w('**Standing alert** (`standing_pose`; angles from straight down between joint centres, + = lower end ahead):')
SP = R['standing_pose']['rows']
sn = {'thigh in the front view: line hip joint to knee joint leans outward': 'thigh in front view, knee outward', 'skull, tooth row snout-down, alert': 'tooth row, snout down, alert', 'skull, tooth row snout-down, walking calmly': 'tooth row, snout down, walking', 'neck, slope of each vertebra C9 to C2': 'slopes of C9 to C2', 'snout tip; eye; skull joint above the ground': 'snout tip; eye; skull joint high', 'distance between the two toe III lines': 'lines of toe III apart', 'upper arm against the shoulder blade': 'upper arm from the shoulder blade', 'centre of mass ahead of the hip joints': 'centre of mass ahead of the hips', 'toe base angle, toes flat on the ground': 'toe base angle, toes flat'}
sr = []
for r in SP:
    if r['what'].startswith('back') or r['what'].startswith('support') or r['what'].startswith('centre of mass above'): continue
    v = r['value']; v = ', '.join(g(x) for x in v) if isinstance(v, list) else g(v)
    u = {'deg above horizontal': 'deg up', 'deg outward': 'deg out', 'deg, upright': 'deg', 'deg, front up +': 'deg'}.get(r['unit'], r['unit'])
    if r['what'] == 'tail': v, u = 'level at the base, 3 to 5 deg down in front, tip 1.67 m high', ''
    if r['what'].startswith('wrist'): v, u = 'in line or 10 to 20 deg down, PALM INWARD, finger joints bent 15 to 25', ''
    q = r['range']; q = '' if q is None else ('%s to %s' % (g(q[0]), g(q[1])) if isinstance(q, list) else str(q))
    sr.append([sn.get(r['what'], r['what']), (v + ' ' + u).strip(), q, lab(r['status'])])
tab(['what', 'value', 'range', ''], sr, 2)
for s in [
    '**Sources**: struts in the leg bones of Daspletosaurus (Bi18), size rule of living birds, neck of MOR 693 (S13), level balance canal of the inner ear (WR09), arms found in place (SR15, L24).',
    '**Balance**: the soles reach from x -0.03 to 0.40 (claw tips 0.44), the centre of mass lies at 0.084. If the finished mesh differs, turn the whole leg about the hip (1 degree moves the foot 30 mm, at most 4); never tilt the body.',
    '**Breathing** (c): one breath in 8 s (5 to 30), 40 percent in; chest sides 6 mm out, belly 8 mm down, throat 2 mm; widest at ribs 6 to 9. Walking: one breath to 2 or 3 strides.',
]: w('- ' + s)
w('**Limits** (`joint_limits`; degrees; published ranges are of bare bones of other animals: Coelophysis (MA21, Bi20), the hand of HS0387 (L24), the jaw of MOR 693 (L15)):')
JL = R['joint_limits']['rows']; lr = []
for r in JL:
    a, b = r['limit']; j = r['joint'].replace('back, each of its 13 joints', 'back, each of 13').replace(' (toes II, III, IV)', ''); m = r['motion']
    m = m.replace('bent toward the palm (-), stretched back (+)', 'to the palm (-), back (+)').replace('upper arm against the shoulder blade, back along the blade (small), forward (large)', 'angle from the blade').replace('front of the thigh turned in (-), out (+)', 'turned in (-), out (+)').replace('front of the foot turned in (-), out (+) against the shank', 'foot turned in (-), out (+)').replace('lower end of the metatarsus in (-), out (+)', 'side: lower end in (-), out (+)').replace('closer (-), wider (+) than standing', 'closer (-), wider (+)').replace('down toward the palm (-), up (+)', 'to the palm (-), up (+)')
    s = r['standing']; uw = r['used_in_the_walk']
    lr.append([j + ': ' + m, '%s to %s' % (g(a, 1), g(b, 1)), g(s, 1) if not isinstance(s, str) else s, '%s to %s' % (g(uw[0], 1), g(uw[1], 1)) if isinstance(uw, list) and uw[0] != uw[1] else '', lab(r['status'])])
tab(['joint and motion', 'limit', 'standing', 'walk', ''], lr, 2)
w('- **What hits what**: with the thigh 0 to 45 degrees forward keep the knee at least 5.5 out, or the thigh cuts into the pubic boot; above 75 forward it presses into the belly. Without the TWIST of the ankle the knee cuts the boot or the foot points 10 to 20 degrees outward. Upper arm at 81 with the elbow at 72: hand meets the chest. The upper arm never points ahead of straight down (at best 39 behind it).')
w('**Small rig for the backbone** (`small_rig`; 21 turning places instead of 76; places e, limits of the neck e after S13, of back and tail c after ML10; up = free end rises). Legs: hip 3 turns, knee 1, ankle 3, toe bases, toe joints, claws.')
SR = [r for r in R['small_rig']['rows']]
rr = []
for r in SR:
    p = r['pivot']
    if 'limit_down_deg' in r: a = ['%s / %s' % (g(r['limit_down_deg'], 1), g(r['limit_up_deg'], 1)), g(r['limit_sideways_deg'], 1), g(r['limit_twist_deg'], 1)]
    else: a = ['-', '-', '-']
    rr.append(['`%s` %s' % (r['body'], r['joint'].replace('sacrum, stiff from B14|S1 to S5|Ca1', 'root').replace('|', '-').replace('end of the flesh', 'tip')), '%.3f, %.3f' % (p[0], p[2])] + a)
tab(['part, joint', 'x, z', 'down / up', 'side +-', 'twist +-'], rr, 2)
w('- Sums: neck without the skull 73.7 down, 60.8 up, 115 to each side; tail 127 down, 140 up, 188 to each side. Showing the limits: all neck joints down brings the snout to 0.95 m, all up to 2.82 m; all to one side turns the head 134 degrees. For the tail show half of the sideways limits (tip 3.1 m aside) and a quarter up and down (tip 3.05 and 0.49 m high). Before a leg (118 kg) lifts, move the hips 0.17 m to the other side.')

# ------------------------------------------------------------------ 10
w('## 10. Walk and poses')
WK = R['walk']
for s in [
    '**Walk** (`walk`, e unless said): 1.33 m/s (0.95 to 1.6), stride 2.00 m (1.8 to 2.4), 1.5 s a stride (1.4 to 2.2; c), each foot 70 percent on the ground (65 to 78), both feet twice 20 percent, lines of left and right toe III 0.16 m apart (0.08 to 0.27), toes 2.5 degrees outward (-8 to 12), foot 27 to 60 mm above the ground in the air (c). From tracks of feet of this size and walking birds and elephants (R16, R17, Bi18).',
    'Hips: up and down 18 mm each way, highest over one leg; sway 28 mm toward the standing foot; yaw 3, roll 1.2, pitch 0.7 degrees. Tail: front third 3.5 degrees each way, farthest left at 57 percent, the rest 1.5, each part 7 to 8 percent later; tip +-0.12 m sideways. Chest and head stay straight ahead, no bird-like bobbing; tooth row 8 degrees down. Arms hang, 2 to 3 degrees of swing.',
]: w('- ' + s)
HL = WK['hind_leg']; c = {n: i for i, n in enumerate(HL['columns'])}
w('**Left leg, one stride** (e, limits of the toes c; degrees and metres, toe base x from the hip joints, y from the middle line; it lands at 0 and leaves the ground at 70 percent, the right leg 50 later; every percent: `walk.hind_leg_every_percent`):')
sel = [r for r in HL['rows'] if r[0] % 10 == 0 or r[0] in (5, 65, 75, 85, 95)]
k = ['percent of stride', 'hip forward', 'hip out', 'hip turned out', 'knee bend', 'ankle bend', 'ankle: lower end out', 'ankle: foot turned out', 'toe base angle']
tab(['%', 'hip forward', 'hip out', 'hip turned out', 'knee bend', 'ankle bend', 'ankle side', 'ankle turned out', 'toe base', 'toe III parts down', 'hips z', 'toe base x, y, z', 'yaw; roll; pitch', 'sway'],
    [[g(r[c[n]], 1) for n in k] + ['/'.join(g(r[c[n]], 0) for n in ('toe III part 1 tips down', 'toe III part 2 tips down', 'claw tips down')), '%.3f' % r[c['hip joint height m']], '%.2f, %.2f, %.3f' % (r[c['toe base ahead of the hips m']], r[c['toe base beside the middle line m']], r[c['toe base height m']]), '; '.join(g(r[c[n]], 1) for n in ('pelvis yaw (+ front to the left)', 'pelvis roll (+ left side up)', 'pelvis pitch (+ front down)')), g(r[c['body sway (+ left) m']])] for r in sel])
w('- The leg is never straight (inside angle of the knee at most 151) and the thigh never swings behind the vertical: still 4 degrees ahead at take-off. Rear pads leave first, the claw tip of toe III last; in the air the toes hang 55 to 60 degrees and close. Small differences of the steps: `walk.uneven`. Starting values under the names of the finished animals: `starting_values`.')
NP = R['named_poses']['rows']; pr = []
for p in NP:
    b = p['body']; L = p['joints']['left_leg']; Q = p['joints']['right_leg']; P = p['places_m']; X = p['joints']
    leg = lambda q: '%s/%s/%s' % (g(q['thigh'], 0), g(q['shank'], 0), g(q['metatarsus'], 0))
    pr.append([p['name'] + ' (%s)' % lab(p['status']), '%.2f; %s; %s' % (b['hip_height_m'], g(b['pelvis_front_up_deg']), g(b['back_turned_left_deg'])), leg(L) + '; ' + leg(Q), '%.2f, %.2f; %.2f, %.2f' % (*p['feet']['left']['base_of_toe_III_m'], *p['feet']['right']['base_of_toe_III_m']), ', '.join(g(x, 0) for x in X['neck_slopes_C9_to_C2']), '%s; %s; %s' % (g(X['tooth_row_snout_down'], 1), X['neck_and_head_turned_left_in_all'], X['jaw_open']), '%s; %s' % (X['upper_arm_to_blade'], X['elbow_inside']), f3(P['snout_tip'], 2), f3(P['tail_tip'], 2)])
w('**Named poses** (`named_poses`, solved with both feet flat and the centre of mass over them; places +-0.03 m; tail and fingers there):')
tab(['pose', 'hips z; front up; back turned', 'thigh/shank/metatarsus left; right', 'toe III bases x, y', 'slopes C9 to C2', 'snout down; neck turned left; jaw', 'upper arm; elbow', 'snout tip', 'tail tip'], pr)

# ------------------------------------------------------------------ 11
w('## 11. Setting')
w('Wide, almost dry bed of a sand river at the end of the dry season, by the last muddy pool: the quarry is a mire where animals died in a drought (`setting`; ground and plants of the area m, picture c). Pale sand with ripples 50 to 90 mm apart, pebble bars, cracked mud plates of 80 to 180 mm, own prints 440 x 320 mm; dry horsetails 0.3 to 0.9 m, far conifers 8 to 20 m, yellowing ginkgos; sun 25 degrees high. No grass, flowers, palms, dunes or jungle.')

# ------------------------------------------------------------------ 12
w('## 12. Figures (folder `figures/`, private)')
OV = {
    'checked_animal_three_views.png': 'START HERE: the animal from side, top and front, from the tables alone, over the skeleton of MOR 693',
    'checked_face_map.png': 'START HERE: face fields, teeth, crest, eye, lips over the skull; head from above',
    'checked_feet_and_hands.png': 'START HERE: left foot from above with pads and claws; left hand from two sides',
    'checked_model_against_evidence.png': 'present training model (orange) against this pack (blue)',
    'checked_proposed_training_model.png': 'trial with the proposed numbers (orange) against this pack (blue)',
    'skull_lateral_USNM4734_rearticulated_bones.png': 'real skull bones of this animal laid together: the outline used',
    'skull_lateral_DINO2560_outline.png': 'DINO 2560, left side, outlines', 'skull_lateral_DINO2560_mouth_shut.png': 'the same with the jaw shut',
    'skull_dorsal_madsen_composite_outline.png': 'Madsen composite from above', 'skull_dorsal_USNM4734_gilmore_outline.png': 'this animal from above with outlines',
    'jaw_rear_USNM4734_gilmore_outline.png': 'rear half of the right lower jaw, three sides', 'skull_back_USNM4734_gilmore_outline.png': 'back of the skull, neck joint marked',
    'skull_2019_mount_USNM4734_left_overlay.png': '2019 mount, left, with my outline', 'skull_2019_mount_USNM4734_right_overlay.png': '2019 mount, right; what is real and cast',
    'jaw_front_V2315_scan_outer.png': 'front lower jaw V2315, scan, outer side', 'jaw_front_V2315_scan_above.png': 'the same from above, sockets',
    'head_model_side.png': 'head from the tables over the bones, side', 'head_model_top.png': 'the same from above', 'head_model_back.png': 'rear cuts over the back of the skull',
    'head_model_front_photo.png': 'head tables through the camera of a front photograph', 'head_sections_check.png': '18 cuts of the head', 'head_model_from_json.png': 'side, top, front from the tables alone', 'head_model_render.png': 'plain views of the head, shut and open',
    'neck_side_USNM8367_gilmore1920_fig18_line.png': 'joined neck of USNM 8367', 'skeleton_side_MOR693_outline_chure_loewen2020_fig3E.png': 'skeleton drawing MOR 693 with flesh outline', 'skeleton_side_DINO11541_chure_loewen2020_fig3D.png': 'skeleton drawing DINO 11541',
    'pelvis_side_MOR693_grid_chure_loewen2020_fig3E.png': 'hips of MOR 693 with grid', 'ribs_side_MOR693_grid_chure_loewen2020_fig3E.png': 'chest of MOR 693 with grid', 'volume_model_MOR693_outlines_bates2009.png': 'volume model of MOR 693, three views',
    'pelvis_left_USNM4734_gilmore1920_pl10_outline.png': 'hip blade of this animal, outline', 'pelvis_USNM4734_gilmore1920_pl8.png': 'its sacrum from the side', 'pelvis_rear_below_USNM4734_gilmore1920_pl9.png': 'hips from behind and below', 'pelvis_front_side_USNM4734_gilmore1920_pl10.png': 'hips from the front: width of the sockets', 'pelvis_and_legs_USNM4734_gilmore1920_pl13.png': 'hips and hind legs of this animal, 1920',
    'foot_left_USNM4734_gilmore1920_fig52_grid.png': 'left foot of this animal, restored', 'wishbone_and_belly_ribs_gilmore1920_fig37_38.png': 'wishbone and belly ribs', 'belly_basket_gilmore1920_fig39.png': 'cut through the belly basket (Gilmore)', 'belly_ribs_USNM4734_gilmore1920_pl15.png': 'belly ribs as found', 'ribs_USNM8367_gilmore1920_fig36.png': 'ribs of USNM 8367', 'wishbone_USNM4734_photo_outline.png': 'wishbone, outline',
    'shoulder_blade_coracoid_madsen1976_pl41_outlines.png': 'shoulder blade and coracoid, outlines', 'arm_bones_madsen1976_pl42_outlines.png': 'arm bones, outlines', 'hand_side_madsen1976_pl44_outlines.png': 'hand bones, outlines', 'ilium_side_below_madsen1976_pl46_outlines.png': 'hip blade from side and below', 'ilium_above_inner_madsen1976_pl47_outlines.png': 'hip blade from above and inside', 'pubis_ischium_madsen1976_pl48_outlines.png': 'pubis and ischium', 'femur_madsen1976_pl50_outlines.png': 'thigh bone from four sides', 'tibia_madsen1976_pl51_outlines.png': 'shin bone', 'tibia_fibula_ankle_madsen1976_pl52_outlines.png': 'shin, calf and ankle bones', 'foot_side_madsen1976_pl54_outlines.png': 'foot bones from the side', 'foot_above_madsen1976_pl53.png': 'foot bones from above',
    'ribs_1_3_5_7_madsen1976_pl39_outlines.png': 'ribs 1, 3, 5, 7', 'ribs_9_11_13_14_madsen1976_pl40_outlines.png': 'ribs 9, 11, 13, 14', 'neck_and_front_back_vertebrae_madsen1976.png': 'neck and first back vertebrae', 'back_vertebrae_madsen1976.png': 'back vertebrae', 'tail_vertebrae_madsen1976.png': 'tail vertebrae and chevrons',
    'mount_1981_USNM4734_two_photos.png': 'mount of 1981, both sides', 'shoulder_blades_USNM4734_gilmore1920_pl5.png': 'both shoulder blades of this animal, left one healed', 'shoulder_blade_right_USNM4734_outline.png': 'its right shoulder blade, outline', 'pelvis_USNM4734_marsh_fig46_outline.png': 'its pubis and ischium after Marsh', 'hand_right_USNM4734_foot_AMNH324_gilmore1920_pl7.png': 'right hand as found; foot of AMNH 324',
    'own_recommended_USNM4734_side.png': 'first version, side (superseded)', 'own_recommended_USNM4734_top.png': 'first version, top (superseded)', 'own_recommended_USNM4734_front.png': 'first version, front (superseded)',
    'skin_allosaurus_all_panels_hendrickx2022_fig8.png': 'all published skin of Allosaurus', 'overlay_scales_allosaurus_juvenile_WDC-DMQ-A053_hendrickx2022_fig8G.png': 'the 143 scales, traced', 'skin_concavenator_tail_foot_hendrickx2022_fig9.png': 'tail and foot skin of Concavenator', 'overlay_concavenator_metatarsus_scutes_fig9F.png': 'its plates beside the metatarsus', 'overlay_concavenator_ankle_scales_fig9G.png': 'its scales at the ankle', 'skin_carnotaurus_hendrickx2022_fig7.png': 'skin of Carnotaurus', 'skin_gorgosaurus_albertosaurus_hendrickx2022_fig11.png': 'skin of two tyrannosaurids', 'skin_daspletosaurus_tarbosaurus_tyrannosaurus_track_hendrickx2022_fig12.png': 'more tyrannosaurid skin, track with skin', 'check_scale_bars_concavenator_hendrickx2022_fig9.png': 'check of the scale bars of Fig. 9',
    'overlay_crest_horn_field_USNM4734_gilmore1920_fig8.png': 'left crest bone: grooves, border of the horn', 'overlay_claw_thumb_USNM4734_gilmore1920_pl7.png': 'thumb claw: bone and horn', 'overlay_pads_track_megalosauripus_TCH1030-T6-L1_left.png': 'pads traced on a track', 'injuries_USNM4734_left_scapula_pl5_and_left_fibula_fig48_gilmore1920.png': 'both old injuries', 'crest_ribs_and_nasal_rim_madsen1976_plate5.png': 'ribs of the crest, lumps of the nose rim', 'crest_ribs_MOR693_chure_loewen2020_fig5.png': 'crest of MOR 693', 'injury_left_fibula_lower_end_fig48_gilmore1920.png': 'lump on the left calf bone',
    'own_face_map_USNM4734.png': 'first face map (superseded)', 'own_sketch_colour_pattern_left_side.png': 'sketch of colours and bars', 'own_sketch_colour_swatches.png': 'all colours as patches',
    'leg_poses_daspletosaurus_bishop2018_part3_fig4.jpg': 'tested leg poses of Daspletosaurus', 'joint_ranges_hindlimb_coelophysis_bishop2020_fig3.png': 'leg joint ranges of Coelophysis', 'neck_four_poses_MOR693_snively2013_fig11.png': 'neck of MOR 693 in four poses', 'neck_sideways_MOR693_snively2013_fig11_inset.png': 'neck turned to both sides', 'neck_strike_head_down_MOR693_snively2013_fig13.png': 'strike with the head down', 'head_posture_inner_ear_allosaurus_witmer_ridgely2009_fig11B.png': 'head with the ear canal level', 'jaw_gape_curves_MOR693_lautenschlager2015_fig7.jpg': 'jaw muscles against gape', 'jaw_gape_open_skulls_lautenschlager2015_fig8.jpg': 'skulls at largest gape',
    'arm_shoulder_elbow_ranges_HS0387_liang2024_fig2.png': 'range of shoulder and elbow', 'hand_shut_and_open_HS0387_liang2024_fig3.png': 'hand open and shut', 'finger_ranges_HS0387_liang2024_fig4.png': 'range of the finger joints', 'tail_swing_curves_coelophysis_bishop2021_fig3C.png': 'tail bending over a stride', 'tail_swing_joint_ranges_coelophysis_bishop2021_fig4A.png': 'size of the swings', 'leg_joint_curves_ostrich_walk_run_hutchinson2015_figS5.png': 'leg joints of an ostrich', 'resting_trace_SGDS18T1_milner2009_fig4.jpg': 'trace of a resting theropod', 'resting_pose_painting_milner2009_fig7.jpg': 'that animal, painted at rest',
    'own_walk_side_view_10_percent_steps.png': 'the walk as sticks, side', 'own_walk_front_view_10_percent_steps.png': 'the walk as sticks, front', 'own_named_poses_stick_figures.png': 'the six poses as sticks', 'scale_types_hendrickx2022_fig2.png': 'names of scale forms', 'skin_tyrannosaurus_bell2017_fig1.jpg': 'skin of Tyrannosaurus',
}
fg = [f['path'].split('/')[-1] for f in E['figures']]; jm = [x for x in fg if 'jurassic_mile' in x]
miss = [x for x in fg if x not in OV and x not in jm]; extra = [x for x in OV if x not in fg]
if miss or extra: print('figures without a line:', miss, 'not in the pack:', extra)
order = [x for x in fg if x.startswith('checked')][:5]; order = [x for x in order if x in OV]
fr = [['`%s`' % x, OV[x]] for x in order + [x for x in fg if x not in order and x in OV]]
fr.append(['`skin_allosaurus_jurassic_mile_photo1.jpg` to `skin_allosaurus_jurassic_mile_photo4.jpg`', 'press photographs of a new skin find, no scale'])
tab(['file', 'shows'], fr, 3)

# ------------------------------------------------------------------ 13
w('## 13. Common mistakes')
MR = [
    ('"Big Al" (MOR 693), "Big Al 2" (SMA 0005) or DINO 11541 called A. fragilis, their skulls copied', 'they are A. jimmadseni: raised crest along the nose, taller crest, straight lower edge of the cheek bone; A. fragilis has blunt nose rims, lower crests, an S-shaped edge, a wider rear skull (CL20)'),
    ('whole bones used as distances between joints', 'hip to knee 0.670 m, the thigh bone is 0.770 m long'),
    ('thigh bone 850 mm, skull 640 mm with a nose at 32 degrees', '770 mm straight; 677 mm, 14.5 degrees'),
    ('legs apart like pillars, knees straight', 'hip joints 0.24 m apart, walking feet 0.16 m; knee 130 degrees standing, at most 151 walking'),
    ('thigh swinging behind the vertical', 'still 4 degrees ahead of it at take-off'),
    ('palms to the ground, arms reaching forward', 'palms face each other; the upper arm stays at least 39 degrees behind straight down'),
    ('chest as wide as deep', '0.62 m wide, 1.09 deep'),
    ('holes of the skull as pits; eye in the middle of the socket', 'one soft hollow of 8 mm; eye in the upper third, 38 x 30 mm open'),
    ('scales as large as fingernails; 20 mm scales quoted for SMA 0005', '3 mm on the side; that piece may be a sauropod (H22)'),
    ('first toe on the ground', 'its claw tip hangs 40 mm up'),
    ('tail hanging or whipping', 'level, stiff in its rear two thirds, tip 1.67 m high'),
    ('lips that snarl, blood, bright pouch', 'lips stay still, mouth clean, plain throat'),
    ('grass, flowers, jungle', 'dry sand river with horsetails, ferns, ginkgos, conifers'),
    ('hip blades or ribs standing out, thighs weighed twice', 'soft forms only; every place counts once: 1,230 kg'),
]
tab(['mistake', 'right'], MR, 2)

# ------------------------------------------------------------------ 14
KEY = {'G20': 'gilmore1920', 'M76': 'madsen1976', 'CL20': 'chure_loewen2020', 'S13': 'snively2013', 'S19': 'snively2019', 'B09': 'bates2009', 'D25': 'dempsey2025', 'H22': 'hendrickx2022', 'E25': 'enriquez2025', 'L24': 'liang2024', 'L15': 'lautenschlager2015', 'SR15': 'senter_robins2015', 'R16': 'razzolini2016', 'R17': 'razzolini2017', 'Bi18': 'bishop2018_part3', 'Bi20': 'bishop2020', 'MA21': 'manafzadeh2021', 'WR09': 'witmer_ridgely2009', 'W01': 'witmer2001', 'ML10': 'mallison2010', 'V8335': 'si_v8335', 'PC16': 'persons_currie2016', 'LEI23': 'lei2023', 'HX15': 'hendrickx2015', 'CA17': 'carr2017', 'LI18': 'li2018', 'CS20': 'cobbsellers2020', 'BR17': 'brown2017horn'}
S = {s['id']: s for s in E['sources']}; back = {v: k for k, v in KEY.items()}


NOTE = {'full text': '', 'full text (paper); the appendices S1 to S4 were not opened: the publisher refuses downloads': ' (paper; its appendices S1 to S4 not opened: the publisher refuses downloads)', 'full text of the pages; the paper behind them not opened': ' (web pages; the paper behind them not opened)', 'news reports and photographs; the animal is not described yet': ' (news reports and photographs; not described yet)', 'secondary: quotes of an appendix that could not be opened': ' (second-hand)', 'abstract only here; the full text was read for the finished animals of this project': ' (abstract; full text read for earlier animals)'}


def ent(s):
    q = NOTE.get(s['opened']); d = s.get('doi') or ''
    if q is None: q = ' (' + s['opened'].replace('full text (', '').replace('full text and ', 'with ').rstrip(')') + ')'
    c = s['citation'].rstrip('. ') + (', doi ' + d if d and d not in s['citation'] else '') + q
    return '**%s** `%s`: %s' % (back[s['id']], s['id'], c) if s['id'] in back else '`%s`: %s' % (s['id'], c)


def lines(L, per):
    for i in range(0, len(L), per): w('- ' + '; '.join(ent(s) for s in L[i:i + per]) + '.')


w('## 14. Sources')
inside = ('head_part', 'individual_file', 'movement_part', 'skeleton_part', 'own', 'project_model', 'velociraptor_pack', 'rhinoskin')
op = [s for s in E['sources'] if s['check'] == 'confirmed' and s['id'] not in inside]; no = [s for s in E['sources'] if s['check'] != 'confirmed']
main = [S[v] for v in KEY.values()]
w('Opened, full text unless said otherwise, and read again by the checker: the ones behind the keys of this brief (key, id in `evidence.json`, citation):')
lines(main, 3)
w('Also opened, used for single rows of `evidence.json` (its ids `own`, `head_part`, `skeleton_part`, `movement_part`, `individual_file`, `project_model`, `velociraptor_pack`, `rhinoskin` mean own tables and files of this project):')
lines([s for s in op if s['id'] not in back], 7)
w('**Not opened** (abstract, quotation or nothing; no number labelled measured rests on them alone):')
lines(no, 6)

# ------------------------------------------------------------------ 15
w('## 15. What could not be opened or found (all %d entries: `not_found`)' % len(E['not_found']))
for s in [
    '**Closed papers and books**: Foster and Chure 2006 (Table 1, leg bones of many Allosaurus; free at econtent.unm.edu for a person with a browser, id 788), Chure 2000 and Loewen 2009 (dissertations), Persons and Currie 2011, Carpenter 2002, 2010, Claessens 2004, Chure and Madsen 1996, Bybee 2006, Hanna 2002, Rayfield 2001, Bates 2010 and 2012, Gatesy, Baker and Hutchinson 2009, Hutchinson and Allen 2009, Rubenson 2004 and 2007, Cullen 2023, Danison 2024, Cuesta 2015, Evanoff and Carpenter 1998; appendix S3.4 of H22 with all skin of Allosaurus.',
    '**Second-hand, not checkable** (4 numbers): range of the arm of this animal (Carpenter 2002 through L24), bands under the neck 5 x 110 mm and plates under the tail (quotations of appendix S3.4 on two web pages), horn of Microraptor claws.',
    '**Bones**: front of the lower jaw, sizes of the single teeth, girth of the thigh bone, lower ends of the ribs, toe claws II to IV and most of the tail of this animal; a complete tail of the species; a true front view of the skull.',
    '**Flesh and skin**: any skin of A. fragilis; lips, tongue, gums, eye, ear, horn; true width of chest and belly; every colour.',
    '**Motion**: joint ranges of the leg, back and tail of any large theropod; twist of the neck; how the shoulder blade lay in the living animal; breathing rate; sound and threat behaviour; a trackway that surely belongs to Allosaurus with its speed.',
    '**Most uncertain numbers of this brief**: share of the tail in the weight (29 percent here, 19 to 21 in published models), length of the thigh bone (750 to 805 mm), width of the trunk (0.54 to 0.76 m), number of tail vertebrae, slope of the shoulder blade, lips, horn of the crest. All 19 open questions with choice, range and reason: `choices`.',
]: w('- ' + s)
t = '\n'.join(o) + '\n'
open(F + 'BRIEF.md', 'w').write(t)
print(len(o), 'lines', len(t) // 1000, 'KB; longest', max(len(x) for x in o)); print('not plain:', sorted(set(x for x in t if ord(x) > 127)))
last = None
for i, x in enumerate(o):
    if x.startswith('## '):
        if last: print('%4d  %s' % (i - last[0], last[1]))
        last = (i, x)
print('%4d  %s' % (len(o) - last[0], last[1]))
