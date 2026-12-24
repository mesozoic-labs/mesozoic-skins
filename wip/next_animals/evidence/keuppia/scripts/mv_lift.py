"""How much weight in water the recommended loop can carry, and how far the body rises and sinks in one stroke. Body numbers estimated."""
import sys, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import mv_ode as F
rho = 1027.0; V0, A = 110.3e-6, np.pi / 4 * .050 * .042
for Cd in (.6, .8):
    for funnel in (20, 45, 70):
        d = 10 + funnel; r = F.run(V0, .16, 40e-6, 1.03, .13, 1.35, .0095, Cd, A, dir_deg=d); u = r['U']; ph = r['ph']; pit = np.radians(10)
        jet = r['F'] * np.sin(np.radians(d)); body = .5 * rho * u ** 2 * np.sin(pit) * np.cos(pit) * 2 * np.pi / 4 * .050 ** 2 * np.cos(pit)      # slender body: lift slope 2 x cross-section
        cross = .5 * rho * (u * np.sin(pit)) ** 2 * 1.1 * .7 * .128 * .045; arms = .5 * rho * (u * np.sin(np.radians(4))) ** 2 * 1.1 * 8 * .188 * .0052; fins = .5 * rho * u ** 2 * .7 * 2 * 208e-6
        tot = jet + body + cross + arms + fins; m = .20 + .9 * .19; a = (tot - tot.mean()) / m; T = 1.35; n = len(a); v = np.cumsum(a) * T / n; v -= v.mean(); z = np.cumsum(v) * T / n; z -= z.mean()
        print(f"Cd {Cd} funnel {funnel} below the axis: speed {r['mean']:.3f} m/s; carried: jet {jet.mean()*1e3:.1f} + body {(body+cross).mean()*1e3:.1f} + arms {arms.mean()*1e3:.1f} + fins {fins.mean()*1e3:.1f} = {tot.mean()*1e3:.1f} mN = {tot.mean()/(.16*9.81)*100:.1f} % of 0.16 kg; heave {z.min()*1e3:.1f} to {z.max()*1e3:.1f} mm, highest at {ph[z.argmax()]:.2f}, lowest at {ph[z.argmin()]:.2f}")
