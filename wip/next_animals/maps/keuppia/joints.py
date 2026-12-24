"""The table of all joint centers for MAP.md. usage: joints.py REPO"""
import sys, os
repo = sys.argv[1]; sys.path.insert(0, repo); os.chdir(repo)
import mujoco
from examples.keuppia_levante.build import MODEL_PATH, ARM_ANGLES
m = mujoco.MjModel.from_xml_path(str(MODEL_PATH)); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
print("| Arm (root angle) | " + " | ".join(str(i) for i in range(10)) + " | tip |"); print("| --- |" + " --- |" * 11)
for a, angle in enumerate(ARM_ANGLES):
    pts = [1000 * d.body(f"arm{a}_{i}").xpos[:2] for i in range(10)] + [1000 * d.site(f"arm{a}_tip").xpos[:2]]
    print(f"| {a} ({angle}°) | " + " | ".join(f"{x:.1f}, {y:.1f}".replace("-", "−") for x, y in pts) + " |")
