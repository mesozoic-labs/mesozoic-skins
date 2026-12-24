"""The recommended swim loop of Keuppia levante, computed from the tables that go into movement.json, checked for closing, joint limits,
arms touching each other, and looked at in pictures. Tables are measured, estimated or chosen as labelled in movement.json."""
import json, sys, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import mv_ode as F
B = '/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/'
J = json.load(open(B + 'joints.json'))['j14']; L = np.array([r[3] for r in J]); S = np.array([r[1] for r in J]) / 188.0; TH = np.array([r[4] for r in J]); LIM = np.array([r[5] for r in J]); T15 = np.r_[TH, .5]; N = 14
rad = np.radians
TT = np.array([1.30, 1.42, 1.28, 1.40]); LOSS = np.array([.14, .11, .15, .12]); LOOP = TT.sum(); FULL = 1.03; MEAN = 0.124
PH = np.round(np.arange(0, 1.0001, .05), 2)
SQ = F.s.copy()                                                                      # 0 = widest, 1 = narrowest: measured shape of three jets
SP = 1 + 0.7 * (np.array([.70, .71, .75, .81, .89, .98, 1.10, 1.20, 1.27, 1.31, 1.33, 1.32, 1.30, 1.23, 1.12, .98, .86, .77, .71, .70, .70]) - 1)
FUN = F.OPEN; GAPE = np.array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, .1, .6, 1, 1, .8, .4, .1, 0])
PITCH = np.array([9.5, 9.6, 9.7, 9.9, 10.1, 10.4, 10.6, 10.8, 10.9, 11.0, 10.9, 10.7, 10.3, 9.9, 9.5, 9.2, 9.0, 9.0, 9.1, 9.3, 9.5])
FAN = np.array([14, 13.5, 12.5, 11.5, 10.5, 9.5, 8.5, 7.5, 6.7, 6.1, 5.6, 5.3, 5.2, 5.5, 6.5, 8, 9.8, 11.5, 12.8, 13.7, 14])
ROOT = np.array([18, 15, 9, 2, -5, -11, -15, -16, -15, -12, -8, -4, 0, 4, 8, 12, 15, 17, 18.5, 19, 18.0])
TIP = np.array([24, 27, 26, 20, 10, -2, -13, -21, -25, -25, -22, -17, -11, -5, 1, 7, 12, 16, 19, 22, 24.0])
def per(x, y): return np.interp(np.asarray(x) % 1.0, PH, y)
OPEN = np.array([8, 11, 13, 14, 14, 13, 12, 11, 10, 9, 9, 9, 10, 11.]); SHUT = np.array([6, 6.5, 6, 5, 4, 3.5, 3, 3, 3, 3, 3, 4, 5, 6.])
DROOP = np.array([-3, -4, -4, -3, -1, 1, 3, 5, 6, 7, 8, 8, 8, 8.])
ARMS = {'I_left': (22.5, 38, 1.00, .00), 'II_left': (67.5, 72, 1.10, .21), 'III_left': (112.5, 108, .90, .47), 'IV_left': (157.5, 142, .95, .68), 'I_right': (22.5, 38, 1.05, .33), 'II_right': (67.5, 72, .95, .56), 'III_right': (112.5, 108, 1.10, .81), 'IV_right': (157.5, 142, .90, .12)}
HOOK = {'I_left': np.array([0] * 11 + [8, 18, 32.]), 'III_right': np.array([0] * 10 + [8, 22, 40, 60.])}
WAVE, SLOW, LAG, FANLAG = 5.0, 4.0, 1.1, 0.15
def strokes(t):
    t = t % LOOP; e = np.r_[0, np.cumsum(TT)]; k = min(int(np.searchsorted(e, t, 'right') - 1), 3); return k, (t - e[k]) / TT[k]
def state(t):
    k, p = strokes(t); q = LOSS[k] / .13; lo = SP[0]
    return dict(stroke=k, phase=p, width=FULL * (1 - LOSS[k] * per(p, SQ)), speed=MEAN / MEANF * (lo + (per(p, SP) - lo) * q), pitch=10 + (per(p, PITCH) - 10) * q + .6 * np.sin(2 * np.pi * (t / LOOP + .3)),
                yaw=1.5 * np.sin(2 * np.pi * t / LOOP), roll=2.0 * np.sin(2 * np.pi * (t / LOOP + .4)), funnel=float(per(p, FUN)), gape=float(per(p, GAPE)), fin_root=per(p, ROOT) * (0.85 + .15 * q), fin_tip=per(p, TIP) * (0.85 + .15 * q))
MEANF = 1.0
_t = np.linspace(0, LOOP, 5400, endpoint=False); MEANF = np.mean([state(x)['speed'] for x in _t]) / MEAN
def cont(t):  # running count of strokes, smooth in time
    k, p = strokes(t); return k + p
def arm(a, t):
    az0, az1, f, own = ARMS[a]; y = 1 if a.endswith('left') else -1; ph = cont(t)
    k = np.array([strokes((t - FANLAG * s * 1.35) % LOOP) for s in S]); g = np.array([(per(p, FAN) - 5.2) / 8.8 for _, p in k]); q = np.array([LOSS[int(i)] / .13 for i, _ in k])
    al = (OPEN * g + SHUT * (1 - g)) * f + WAVE * S * np.sin(2 * np.pi * (ph - LAG * S + .07 * list(ARMS).index(a))) + SLOW * S * np.sin(2 * np.pi * (t / LOOP - .25 * S + own))
    if a in HOOK: al = al + HOOK[a] * (0.8 + .2 * np.sin(2 * np.pi * (t / LOOP + own)))
    az = np.interp(np.arange(N), [0, 2, 8, 13], [az0, az0, az1, az1]) + 6 * S * np.sin(2 * np.pi * (t / LOOP + own + .3)); al, az, dr = rad(al), rad(az), rad(DROOP)
    D = np.c_[np.cos(al), y * np.sin(al) * np.sin(az), np.sin(al) * np.cos(az)]; D = np.c_[D[:, 0] * np.cos(dr) - D[:, 2] * np.sin(dr), D[:, 1], D[:, 0] * np.sin(dr) + D[:, 2] * np.cos(dr)]
    r = np.array([0, y * np.sin(rad(az0)), np.cos(rad(az0))]); p = [11.5 * r]
    for l, d in zip(L, D): p.append(p[-1] + l * d)
    n = np.r_[np.cos(rad(24)), np.sin(rad(24)) * r[1:]]; dd = np.vstack([n, D]); return np.array(p), np.degrees(np.arccos(np.clip((dd[:-1] * dd[1:]).sum(1), -1, 1)))
if __name__ == '__main__':
    print('mean of the speed table', SP[:-1].mean().round(3), 'loop', LOOP, 's; way per stroke', [round(float(np.mean([state(x)['speed'] for x in np.linspace(sum(TT[:i]), sum(TT[:i + 1]) - 1e-6, 400)]) * TT[i]), 3) for i in range(4)], 'm; whole way', round(MEAN * LOOP, 3))
    t = np.linspace(0, LOOP, 109)[:-1]; st = [state(x) for x in t]; print('speed', min(s['speed'] for s in st), max(s['speed'] for s in st), 'width', min(s['width'] for s in st), max(s['width'] for s in st), 'pitch', min(s['pitch'] for s in st), max(s['pitch'] for s in st))
    lines = {a: np.array([arm(a, x)[0] for x in t]) for a in ARMS}; bend = {a: np.array([arm(a, x)[1] for x in t]) for a in ARMS}
    print('largest bend over limit', max(float((bend[a] - LIM).max()) for a in ARMS)); [print(a, 'tip travel in x, y, z mm', np.ptp(lines[a][:, -1], axis=0).round(1), 'turn of the whole arm', int(bend[a][:, 1:].sum(1).min()), 'to', int(bend[a][:, 1:].sum(1).max()), 'largest step between frames mm', float(np.linalg.norm(np.diff(np.r_[lines[a], lines[a][:1]], axis=0), axis=2).max().round(1))) for a in ARMS]
    tw = np.interp(np.linspace(2, 14, 37), np.arange(15), T15); res = lambda p: np.array([np.interp(np.linspace(2, 14, 37), np.arange(15), p[:, c]) for c in range(3)]).T; ks = list(ARMS); m = {}
    for i in range(8):
        for k in range(i + 1, 8): m[ks[i], ks[k]] = min(float((np.linalg.norm(res(lines[ks[i]][n])[:, None] - res(lines[ks[k]][n])[None], axis=2) - (tw[:, None] + tw[None]) / 2).min()) for n in range(0, 108, 3))
    print('closest pairs', sorted(((round(v, 1), k) for k, v in m.items()))[:6])
    # mean stroke: lines at every 5 percent (loss 13 percent, no slow swing, 1.35 s)
    SLOW = 0.0; LOSS[:] = .13; TT[:] = 1.35; mean = {a: [[[round(float(c), 1) for c in q] for q in arm(a, 1.35 + 1.35 * p)[0]] for p in PH[:-1]] for a in ARMS}
    json.dump(dict(phase=PH[:-1].tolist(), lines=mean), open(B + 'poses/loop_mean_stroke.json', 'w'))
    cols = [(200, 0, 0), (230, 120, 0), (0, 140, 0), (0, 90, 200), (255, 110, 110), (240, 180, 80), (110, 200, 110), (110, 170, 250)]; im = Image.new('RGB', (1500, 6 * 210), (255, 255, 255)); d = ImageDraw.Draw(im); K = 1.9
    for r, p in enumerate((0, .2, .4, .6, .75, .9)):
        w = FULL * (1 - .13 * per(p, SQ)); d.text((8, 8 + 210 * r), f'phase {p}', fill=(0, 0, 0))
        for v, ax in enumerate((1, 2)):
            cx, cy = 290 + 740 * v, 105 + 210 * r; q = np.linspace(0, 2 * np.pi, 60); d.line([(cx + (-72 + 56 * np.cos(x)) * K, cy - (25 if ax == 1 else 21) * w * np.sin(x) * K) for x in q], fill=(90, 90, 90), width=2)
            a1, a2 = rad(per(p, ROOT)), rad(per(p, TIP)); f1 = (17, 7.5); mid = (f1[0] + 10 * np.cos(a1), f1[1] + 10 * np.sin(a1)); tip = (mid[0] + 10 * np.cos(a2), mid[1] + 10 * np.sin(a2)); k = ax - 1
            for sg in ((1, -1) if ax == 1 else (1,)): d.line([(cx + x * K, cy - sg * z[k] * K) for x, z in ((-112, f1), (-110, mid), (-108.6, tip))], fill=(150, 0, 150), width=4)
            for m, a in enumerate(ARMS):
                pt = np.array(mean[a][int(round(p * 20))]); [d.line([(cx + pt[i + u][0] * K, cy - pt[i + u][ax] * K) for u in (0, 1)], fill=cols[m], width=max(1, int(TH[i] * K))) for i in range(14)]
    im.save(B + 'poses/loop_check.png')
