"""How the feet of the finished animals land: the way of the joint of the toes in the last frames before it stands, mm."""
import sys, numpy as np, mujoco
from pathlib import Path
S = Path("/tmp/claude-0/s/175075497205/scratchpad/verify/rebuilds")
for name, folder, toes in (("triceratops", S / "trike_2/tree/build/triceratops_horridus", None), ("stegosaurus", S / "last-stegosaurus_stenops/tree/build/stegosaurus_stenops", None), ("velociraptor", S / "raptor_2/tree/build/velociraptor_mongoliensis", None)):
    w = np.load(folder / "walk.npz"); print(name, {k: w[k].shape for k in w.files})
    m = mujoco.MjModel.from_xml_path(str(folder / "bones.xml")); d = mujoco.MjData(m)
    names = [m.body(i).name for i in range(m.nbody)]
    print("   ", [x for x in names if "left" in x])
print()
for name, folder, foot, order in (("triceratops hind", S / "trike_2/tree/build/triceratops_horridus", "left_toes", "hind"), ("triceratops fore", S / "trike_2/tree/build/triceratops_horridus", "left_fingers", "fore"), ("stegosaurus hind", S / "last-stegosaurus_stenops/tree/build/stegosaurus_stenops", "left_toes", "hind"), ("stegosaurus fore", S / "last-stegosaurus_stenops/tree/build/stegosaurus_stenops", "left_fingers", "fore")):
    w = np.load(folder / "walk.npz"); m = mujoco.MjModel.from_xml_path(str(folder / "bones.xml")); d = mujoco.MjData(m)
    b = m.body(foot).id; p = []
    for q in w["qpos"]:
        d.qpos[:] = q; mujoco.mj_kinematics(m, d); p.append(d.xpos[b].copy())
    p = np.array(p); step = np.diff(p[:, 0]) * 1000
    # a landing is where the step falls from over 30 mm to under 10
    still = step < 12
    land = [i for i in range(14, len(step) - 3) if still[i] and not still[i - 1] and still[i + 1]]
    fps = 1 / np.diff(w["times"]).mean(); speed = (w["qpos"][-1, 0] - w["qpos"][0, 0]) / (len(p) - 1) * fps
    print(f"{name}: {fps:.0f} frames a second, {speed:.2f} m/s")
    for l in land[:2]:
        print("   mm a frame before it lands:", step[l - 10 : l + 3].round(0).tolist(), " height of the joint, mm:", (1000 * p[l - 6 : l + 2, 2]).round(0).tolist(), f" last step {step[l-1] / 1000 * fps / speed:.2f} times the body's speed")
