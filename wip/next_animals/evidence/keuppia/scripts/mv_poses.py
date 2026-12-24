"""Recommended poses of Keuppia levante as arm centre lines (mm) and bend per joint. Everything here is CHOSEN, shaped after measured
poses of living octopuses. Swimming poses: animal axes, origin at the mouth, x toward the arms, y to the animal's left, z to the back.
Floor poses: x = heading, y = left, z = height above the ground, mouth above x = y = 0.
Joint 1 counts from the neutral pose of fossils.json (first piece 24 degrees off the body axis), the others from a straight arm."""
import json, numpy as np
from PIL import Image, ImageDraw
B = '/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/'
J = json.load(open(B + 'joints.json'))['j14']; L = np.array([r[3] for r in J]); TH = np.array([r[4] for r in J]); LIM = np.array([r[5] for r in J]); N = 14
T15 = np.r_[TH, 0.5]; R0 = 11.5; NEUTRAL = 24.0; EYE = np.array([-15.6, 13.0, 8.0]); WEB = 26.0
ARMS = ['I_left', 'II_left', 'III_left', 'IV_left', 'I_right', 'II_right', 'III_right', 'IV_right']
PHI = {'I': 22.5, 'II': 67.5, 'III': 112.5, 'IV': 157.5}      # degrees from the middle of the back, fossils.json
rad = np.radians
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def sidey(a): return 1 if a.endswith('left') else -1
def frame(p): return np.array([np.cos(rad(p)), 0, np.sin(rad(p))]), np.array([-np.sin(rad(p)), 0, np.cos(rad(p))]), np.array([0, 1.0, 0])
def radial(a, p): f = rad(PHI[a.split('_')[0]]); _, u, l = frame(p); return np.cos(f) * u + sidey(a) * np.sin(f) * l
def neutral(a, p): return np.cos(rad(NEUTRAL)) * frame(p)[0] + np.sin(rad(NEUTRAL)) * radial(a, p)
def path(base, D):
    p = [np.asarray(base, float)]
    for l, d in zip(L, D): p.append(p[-1] + l * d)
    return np.array(p)
def bends(D, first): d = np.vstack([unit(first), D]); return np.degrees(np.arccos(np.clip((d[:-1] * d[1:]).sum(1), -1, 1)))
P = {}
# ---------------------------------------------------------------- swimming poses
j = np.arange(N); AZT = {'I': 38, 'II': 72, 'III': 108, 'IV': 142}           # the four arms of a side draw together toward the tips: two loose bundles
def sw(name, alpha, droop, note, wob=lambda k: np.zeros(N), hook={}, bundle=True):
    """alpha: degrees between each piece and the body axis; droop: degrees by which the pieces are tilted toward the back"""
    out = {}; dr = rad(np.broadcast_to(np.array(droop, float), N))
    for k, a in enumerate(ARMS):
        n = a.split('_')[0]; az = rad(np.interp(j, [0, 2, 8, 13], [PHI[n], PHI[n], AZT[n], AZT[n]]) if bundle else np.full(N, PHI[n]))
        al = rad(np.array(alpha(k), float) + np.array(wob(k), float) + np.array(hook.get(a, np.zeros(N)), float))
        D = np.c_[np.cos(al), sidey(a) * np.sin(al) * np.sin(az), np.sin(al) * np.cos(az)]
        D = np.c_[D[:, 0] * np.cos(dr) - D[:, 2] * np.sin(dr), D[:, 1], D[:, 0] * np.sin(dr) + D[:, 2] * np.cos(dr)]
        out[a] = (path(R0 * radial(a, 0), D), bends(D, neutral(a, 0)))
    P[name] = dict(arms=out, note=note, frame='animal axes, mouth at 0,0,0')
droop = [-3, -4, -4, -3, -1, 1, 3, 5, 6, 7, 8, 8, 8, 8]
h1 = np.where(j >= 10, [0] * 10 + [18, 48, 88, 130], 0); h2 = np.where(j >= 11, [0] * 11 + [14, 34, 60], 0)
f_open = [8, 11, 13, 14, 14, 13, 12, 11, 10, 9, 9, 9, 10, 11]; f_shut = [6, 6.5, 6, 5, 4, 3.5, 3, 3, 3, 3, 3, 4, 5, 6]; fac = [1.0, 1.1, 0.9, 0.95, 1.05, 0.95, 1.1, 0.9]
wv = lambda k, ph, A=4: A * (j / 13) * np.sin(2 * np.pi * (ph - 0.35 * j / 13 + 0.07 * k))
sw('trail_full', lambda k: np.array(f_open) * fac[k], droop, 'phase 0.95 to 0 of the loop: mantle full, fan widest, before the next jet', lambda k: wv(k, 0.95), {'I_left': h2, 'III_right': h1})
sw('trail_squeezed', lambda k: np.array(f_shut) * fac[k], droop, 'phase 0.55 to 0.65 of the loop: mantle narrow, arms drawn together', lambda k: wv(k, 0.55, 3), {'I_left': h2 * 0.8, 'III_right': h1 * 0.85})
sw('escape_jet', lambda k: np.array([7, 5, 4, 3, 2.5, 2, 2, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5]) * fac[k], 0, 'hard jet away from danger: all arms straight and pressed together, fins folded')
u_open = [50, 72, 84, 88, 90, 91, 93, 96, 102, 113, 131, 155, 183, 213]; u_pow = [16, 28, 36, 41, 44, 46, 49, 55, 64, 76, 91, 108, 126, 142]; uf = [1.0, 1.0, 0.97, 0.93, 1.0, 1.02, 0.96, 0.95]
sw('umbrella_open', lambda k: np.array(u_open) * uf[k], 0, 'arm stroke, arms wide open, tips hooked toward the mantle end', bundle=False)
sw('umbrella_closing', lambda k: np.array(u_pow) * uf[k], 0, 'arm stroke, middle of the fast closing: near half almost straight, outer third still hooked', bundle=False)
sw('defence_jet', lambda k: np.array([14, 22, 28, 30, 30, 30, 34, 48, 78, 120, 168, 222, 282, 345], float), 0, 'backward jet in the raised-arm posture: front pair lifted, the others tucked with coiled tips, suckers on the outer side', bundle=False)
for a in ('I_left', 'I_right'):
    al = rad(np.array([20, 48, 72, 84, 86, 78, 58, 28, -14, -66, -122, -182, -246, -312], float)); D = np.c_[np.cos(al), np.full(N, sidey(a) * 0.16), np.sin(al)]; D /= np.linalg.norm(D, axis=1)[:, None]
    P['defence_jet']['arms'][a] = (path(R0 * radial(a, 0), D), bends(D, neutral(a, 0)))
# ---------------------------------------------------------------- floor poses
def fl(name, z0, crown, spec, note, order=ARMS, mantle=None):
    """arms laid on the floor one after another; where an arm crosses one that already lies there it is lifted over it.
    spec: per arm the plan heading of each piece (0 = forward, 90 = left) and its slope (down negative)"""
    out = {}; laid = []; t = np.arange(0, 14.01, 0.25); rr = np.interp(t, np.arange(15), T15 / 2); c = np.array([0, 0, z0], float)
    for a in order:
        hd = rad(np.array(spec[a][0], float)); pt = rad(np.array(spec[a][1], float)); b = c + R0 * radial(a, crown); need = np.zeros(15)
        for it in range(14):
            pth = [b]
            for k in range(14):
                z1 = max(pth[-1][2] + L[k] * np.sin(pt[k]), T15[k + 1] / 2, need[k + 1]); dz = np.clip(z1 - pth[-1][2], -0.97 * L[k], 0.9 * L[k]); h = np.sqrt(L[k] ** 2 - dz ** 2)
                pth.append(pth[-1] + np.array([np.cos(hd[k]) * h, np.sin(hd[k]) * h, dz]))
            pth = np.array(pth); q = np.array([np.interp(t, np.arange(15), pth[:, i]) for i in range(3)]).T; worst = 0
            for (o, ro) in laid:
                d = np.hypot(q[:, None, 0] - o[None, :, 0], q[:, None, 1] - o[None, :, 1]); s2 = rr[:, None] + ro[None] + 0.4
                lack = np.where(d < s2, o[None, :, 2] + np.sqrt(np.maximum(s2 ** 2 - d ** 2, 0)), 0).max(1) - q[:, 2]
                for m in np.nonzero(lack > 0.15)[0]:
                    if t[m] < 1.5: continue
                    for k1 in (int(t[m]), min(int(t[m]) + 1, 14)):
                        if k1 > 0: need[k1] = max(need[k1], pth[k1, 2] + lack[m]); worst = max(worst, lack[m])
            if worst < 0.15: break
        laid.append((q, rr)); D = np.diff(pth, axis=0) / L[:, None]; out[a] = (pth, bends(D, neutral(a, crown)))
    ax, u, l = frame(crown); eye = c + EYE[0] * ax + EYE[2] * u
    P[name] = dict(arms={a: out[a] for a in ARMS}, note=note, frame='ground axes: x = heading, y = left, z above the ground, mouth above 0,0', mouth_height_mm=z0, crown_axis_slope_deg=crown, eye_height_mm=round(float(eye[2]), 1), eye_x_mm=round(float(eye[0]), 1), **(mantle or {}))
def mir(s): return {**{k + '_left': v for k, v in s.items()}, **{k + '_right': ([-x for x in v[0]], v[1]) for k, v in s.items()}}
fI, fII, fIII, fIV = [-48, -46, -32, -10] + [0] * 10, [-54, -40, -16, 0] + [0] * 10, [-62, -46, -20, -2] + [0] * 10, [-66, -38, -8, 0] + [0] * 10
rest = mir({'I': ([20, 27, 51, 88, 128, 166, 198, 228, 262, 305, 354, 408, 467, 530], fI), 'II': ([62, 74, 103, 144, 181, 216, 249, 285, 325, 372, 424, 483, 546, 613], fII),
            'III': ([106, 118, 150, 190, 228, 264, 300, 339, 382, 431, 486, 548, 614, 682], fIII), 'IV': ([154, 151, 135, 100, 64, 31, 0, -33, -71, -115, -165, -221, -282, -346], fIV)})
rest['II_right'] = ([-60, -61, -43, -9, 28, 65, 102, 141, 184, 232, 286, 345, 409, 475], [-52, -48, -24, -4] + [0] * 10)
fl('rest_awake', 44, -70, rest, 'awake on the bottom: head up, mantle sagging behind it, arms folded in loops round the body', ['III_left', 'III_right', 'IV_left', 'IV_right', 'I_left', 'II_left', 'II_right', 'I_right'],
   dict(mantle_axis_slope_deg=6, mantle_centre=[-84, 0, 30], mantle_height_factor=0.9, mantle_text='the soft mantle lies on the loops of the third arms behind the head, sagged to 0.9 of its height, rear end a little lower than the neck; its top is about 49 mm above the ground, 12 mm below the pupil'))
crawl = {
 'I_left': ([14, 16, 18, 18, 16, 14, 12, 8, 0, -14, -34, -60, -92, -130], [-18, 8, 20, 6, -14, -28, -30, -22, -10, 2, 10, 16, 20, 22]),
 'I_right': ([-24, -30, -34, -34, -34, -34, -20, 26, 70, 100, 130, 165, 205, 250], [-42, -36, -30, -24, -16, -8, 0, 0, 0, 0, 0, 0, 0, 0]),
 'II_left': ([58, 58, 58, 57, 56, 56, 78, 122, 160, 190, 222, 258, 300, 345], [-48, -38, -28, -20, -12, -6, 0, 0, 0, 0, 0, 0, 0, 0]),
 'II_right': ([-64, -72, -78, -84, -92, -102, -114, -128, -146, -168, -196, -230, -270, -315], [-26, -2, -10, -24, -34, -36, -28, -14, 0, 0, 0, 0, 0, 0]),
 'III_left': ([108, 118, 128, 136, 146, 158, 170, 184, 200, 220, 246, 278, 316, 360], [-42, -14, -16, -26, -30, -24, -8, 0, 0, 0, 0, 0, 0, 0]),
 'III_right': ([-112, -122, -130, -132, -134, -136, -118, -74, -36, -6, 26, 62, 104, 150], [-58, -40, -26, -16, -8, -4, 0, 0, 0, 0, 0, 0, 0, 0]),
 'IV_left': ([152, 162, 166, 166, 166, 166, 150, 106, 66, 34, 2, -34, -76, -122], [-64, -36, -20, -12, -6, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
 'IV_right': ([-152, -166, -174, -178, -180, -178, -174, -168, -160, -148, -130, -106, -76, -40], [-62, -30, -18, -14, -8, -2, 0, 0, 0, 0, 0, 0, 0, 0])}
fl('crawl', 44, -70, crawl, 'crawling forward (+x): I right, II left, III right and IV left are down and push (foot at joints 7 and 8), I left reaches, the other three drag', ARMS,
   dict(mantle_axis_slope_deg=-12, mantle_centre=[-78, 0, 38], mantle_text='the mantle is carried as a ball behind the head, not touching the ground, rear end a little higher than the neck'))
def lane(az0, ylane, curl, first, R=R0, look=26):
    x, y = R * np.cos(rad(az0)), R * np.sin(rad(az0)); h = float(az0); o = []
    for k in range(14):
        want = np.degrees(np.arctan2(ylane - y, -look)) % 360; m = min(LIM[k] - 6, 46); m = 0 if k == 0 else 20 if k == 1 else m
        h = h + np.clip(want - h, -m, m) if k < 14 - len(curl) else h + curl[k - (14 - len(curl))]; o.append(h); c = np.cos(rad(first)) if k == 0 else 1; x += L[k] * c * np.cos(rad(h)); y += L[k] * c * np.sin(rad(h))
    return o
s1 = lambda v: [v] + [0] * 13
asleep = mir({'I': (lane(22, 66, [-34, -48, -58, -66], -38), s1(-38)), 'II': (lane(67, 54, [34, 48, 58, 66], -40), s1(-40)), 'III': (lane(112, 42.5, [-10, -24, -40, -58], -41), s1(-41)), 'IV': (lane(158, 30, [24, 42, 56, 66], -48), s1(-48))})
asleep['I_right'] = ([-h for h in lane(22, 66, [30, 44, 56, 64], -38)], s1(-38))
fl('rest_asleep', 20, -80, asleep, 'asleep: mantle flat on the ground, arms swept back along both sides of the body, tips curled, suckers outward', ['IV_left', 'IV_right', 'III_left', 'III_right', 'II_left', 'II_right', 'I_left', 'I_right'],
   dict(mantle_axis_slope_deg=-11, mantle_centre=[-86, 0, 23.5], mantle_text='the mantle lies on the ground, head end lower by 11 degrees (measured in Octopus laqueus)'))
# ---------------------------------------------------------------- report, checks, drawings
def res(p, n=49): return np.array([np.interp(np.linspace(2, 14, n), np.arange(15), p[:, c]) for c in range(3)]).T
def closest(p, q):  # smallest free distance between two arms; the first two pieces are left out, there the web ties them together
    a, b = res(p), res(q); t = np.interp(np.linspace(2, 14, 49), np.arange(15), T15); return float((np.linalg.norm(a[:, None] - b[None], axis=2) - (t[:, None] + t[None]) / 2).min())
def web(v):  # distance of neighbouring arms 26 mm out, over the same in the neutral pose
    at = lambda p: np.array([np.interp(WEB, np.r_[0, np.cumsum(L)], p[:, c]) for c in range(3)]); ring = ['I_left', 'II_left', 'III_left', 'IV_left', 'IV_right', 'III_right', 'II_right', 'I_right']; nn = {a: R0 * radial(a, 0) + WEB * neutral(a, 0) for a in ring}
    return [round(float(np.linalg.norm(at(v[ring[i]][0]) - at(v[ring[(i + 1) % 8]][0])) / np.linalg.norm(nn[ring[i]] - nn[ring[(i + 1) % 8]])), 2) for i in range(8)]
out = {}; COL = [(200, 0, 0), (230, 120, 0), (0, 140, 0), (0, 90, 200), (255, 110, 110), (240, 180, 80), (110, 200, 110), (110, 170, 250)]
for n, v in P.items():
    o = {}; worst = []
    for a, (p, b) in v['arms'].items():
        o[a] = dict(points=[[round(float(c), 1) for c in q] for q in p], bend_deg=[round(float(x)) for x in b]); worst += [(a, i + 1, round(float(b[i])), int(LIM[i])) for i in range(N) if b[i] > LIM[i] + 0.5]
    pts = np.vstack([p for p, _ in v['arms'].values()]); ks = list(v['arms']); hit = [(ks[i], ks[k], round(closest(v['arms'][ks[i]][0], v['arms'][ks[k]][0]), 1)) for i in range(8) for k in range(i + 1, 8)]; hit = [h for h in hit if h[2] < -0.5]
    w = web(v['arms']); out[n] = {**{k: x for k, x in v.items() if k != 'arms'}, 'span_mm': [round(float(np.ptp(pts[:, c]))) for c in range(3)], 'web_width_against_neutral': w, 'arms': o}
    print(n, 'span', out[n]['span_mm'], 'eye', v.get('eye_height_mm'), 'web', w, '\n   over limit', worst[:8], 'overlaps', hit[:8])
json.dump(out, open(B + 'poses/poses.json', 'w')); S = 2.0
def draw(n):
    v = P[n]; W, H = 700, 420; im = Image.new('RGB', (W * 2, H), (255, 255, 255)); d = ImageDraw.Draw(im); floor = 'mouth_height_mm' in v; cx0 = 330 if floor else 200
    for k, (cy, ay, t) in enumerate(((210, 1, 'seen from above, left side up'), (330 if floor else 210, 2, 'seen from its right side'))):
        cx = cx0 + k * W; d.text((10 + k * W, 6), n + ', ' + t + ', x to the right', fill=(0, 0, 0))
        if ay == 2 and floor: d.line([(k * W, cy), (k * W + W, cy)], fill=(150, 150, 150))
        if floor:
            m = v['mantle_centre']; sl = rad(-v['mantle_axis_slope_deg']); tt = np.linspace(0, 2 * np.pi, 60); ex, ez = 56 * np.cos(tt), (25 if ay == 1 else 21) * np.sin(tt)
            X = m[0] + (ex if ay == 1 else ex * np.cos(sl) + ez * np.sin(sl)); Y = m[ay] + (ez if ay == 1 else -ex * np.sin(sl) + ez * np.cos(sl)); d.line([(cx + x * S, cy - y * S) for x, y in zip(X, Y)], fill=(120, 120, 120), width=2)
            ex, ez = v['eye_x_mm'], v['eye_height_mm']; e = [(ex, 13), (ex, -13)] if ay == 1 else [(ex, ez)]; [d.ellipse([cx + x * S - 14, cy - y * S - 14, cx + x * S + 14, cy - y * S + 14], outline=(0, 0, 0)) for x, y in e]
        else:
            tt = np.linspace(0, 2 * np.pi, 60); d.line([(cx + (-72 + 56 * np.cos(x)) * S, cy - (25 if ay == 1 else 21) * np.sin(x) * S) for x in tt], fill=(120, 120, 120), width=2)
        for m, (a, (p, b)) in enumerate(v['arms'].items()):
            for i in range(14): d.line([(cx + p[i + u][0] * S, cy - p[i + u][ay] * S) for u in (0, 1)], fill=COL[m], width=max(1, int(TH[i] * S)))
            d.text((cx + p[-1][0] * S, cy - p[-1][ay] * S), a.replace('_left', ' l').replace('_right', ' r'), fill=(0, 0, 0))
    return im
names = list(P); rows = [draw(n) for n in names]
for part, sel in (('check1', rows[:3]), ('check2', rows[3:6]), ('check3', rows[6:])):
    im = Image.new('RGB', (1400, 420 * len(sel)), (255, 255, 255)); [im.paste(r, (0, 420 * i)) for i, r in enumerate(sel)]; im.save(B + f'poses/{part}.png')
print(names)
