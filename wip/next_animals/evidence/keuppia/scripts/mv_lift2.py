"""As mv_lift.py, for a heavier animal: how much weight in water is carried when body and funnel point further down. Estimated."""
import sys, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import mv_ode as F
rho = 1027.0; V0, A = 110.3e-6, np.pi / 4 * .050 * .042
for Cd in (.6, .8):
    for loss, T in ((.13, 1.35), (.16, 1.35), (.16, 1.2), (.18, 1.1)):
        for pitch, funnel in ((10, 20), (15, 25), (20, 30)):
            d = pitch + funnel; r = F.run(V0, .16, 40e-6, 1.03, loss, T, .0095, Cd, A, dir_deg=d); u = r['U']; pit = np.radians(pitch)
            jet = r['F'] * np.sin(np.radians(d)); body = .5 * rho * u ** 2 * np.sin(pit) * np.cos(pit) * 2 * np.pi / 4 * .050 ** 2 * np.cos(pit)
            cross = .5 * rho * (u * np.sin(pit)) ** 2 * 1.1 * .7 * .128 * .045; fins = .5 * rho * u ** 2 * .7 * 2 * 208e-6 * min(2, pitch / 10); arms = .5 * rho * (u * np.sin(np.radians(4))) ** 2 * 1.1 * 8 * .188 * .0052
            tot = jet + body + cross + arms + fins
            print(f"Cd {Cd} loss {loss} T {T} pitch {pitch} funnel {funnel}: speed {r['mean']:.3f} m/s, carried {tot.mean()*1e3:.1f} mN = {tot.mean()/(.16*9.81)*100:.1f} % (jet {jet.mean()*1e3:.1f}, body {(body+cross).mean()*1e3:.1f}, fins {fins.mean()*1e3:.1f}); mean thrust {r['F'].mean()*1e3:.1f} mN")
