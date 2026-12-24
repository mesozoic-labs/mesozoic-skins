"""Load on the mound of test_locomotion_courses.py and touchdowns per foot, for the checkout in the current folder."""
import mujoco, numpy as np
from examples.shared.footfalls import swing_events
from examples.shared.ground_contacts import GroundContacts
from examples.shared.locomotion_courses import Course, Mound
from examples.stegosaurus_stenops.build import MODEL_PATH
from examples.stegosaurus_stenops.walk import WalkController
for x in (1.30, 1.36, 1.42, 1.48, 1.54):
    course = Course(mounds=(Mound(x=x, y=0.25, x_radius=0.35, y_radius=0.25, height=0.035),))
    m = course.model(MODEL_PATH); d = mujoco.MjData(m); course.reset(m, d)
    pads = {leg: [m.geom(i).name for i in np.flatnonzero((m.geom_bodyid == m.body(leg + "_foot").id) & (m.geom_contype != 0))] for leg in ("lf", "rf", "lh", "rh")}
    probe, c, peak, load, gap, tilt = GroundContacts(m, pads, course.surface_names()), WalkController(m), 0, [], [], 0
    for step in range(round(7 / m.opt.timestep)):
        c.step(d); mujoco.mj_step(m, d)
        if step % 10 == 0:
            mujoco.mj_forward(m, d); s = probe.measure(m, d); peak = max(peak, s.surface_loads[1])
            load.append(s.loads > 0.01 * mujoco.mj_getTotalmass(m) * 9.81); gap.append(s.clearance)
            tilt = max(tilt, 2 * np.degrees(np.arcsin(np.hypot(*d.qpos[4:6]))))
    print(f"mound x {x:.2f}: peak load {peak:7.0f} N, touchdowns {[len(swing_events(a, b)[0]) for a, b in zip(np.array(load).T, np.array(gap).T)]}, tilt {tilt:.2f} deg")
