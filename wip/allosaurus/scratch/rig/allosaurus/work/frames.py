"""frames.py NAME OUT CAMERA FRAME ... : frames of build/NAME.npz with the weights of rigging.py as they stand now. CAMERA: foot, foot_behind, knee, hip, groin, throat, side, ahead"""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from look import *
name, out, cameras, *picks = sys.argv[1:]; stage = Stage((640, 520)); q = np.load(R / f"build/{name}.npz")["poses"]; pictures = []
# bone to look at, shift, distance, azimuth, elevation, angle of view
VIEWS = {"foot": ("left_toe_3", (.02, 0, .12), 2.4, 90, 3, 20), "foot_behind": ("left_toe_3", (.0, 0, .12), 2.4, 150, 3, 20), "foot_in": ("left_toe_3", (.0, 0, .12), 2.4, -60, 3, 20), "leg": ("left_shin", (0, 0, -.25), 5.2, 90, 3, 20), "leg_behind": ("left_shin", (0, 0, -.25), 5.2, 140, 3, 20),
         "hip": ("trunk", (.1, .2, -.35), 6, 90, 3, 20), "hip_ahead": ("trunk", (.1, .1, -.35), 6, 35, 3, 20), "side": ("trunk", (-.8, 0, -.45), 21, 90, 3, 20), "ahead": ("trunk", (.6, 0, -.55), 12, 20, 3, 17), "arm": ("left_forearm", (.1, 0, -.15), 3.4, 90, 3, 20), "head": ("skull", (.2, 0, 0), 3.4, 60, 3, 20)}
for camera in cameras.split(","):
    bone, shift, far, azimuth, up, fovy = VIEWS[camera]
    for k in map(int, picks):
        stage.data.qpos[:] = q[k]; mujoco.mj_kinematics(stage.model, stage.data)
        pictures.append((f"{camera} {k}", stage.shot(q[k], stage.data.body(bone).xpos + np.array(shift), far, azimuth, up, fovy)))
page(pictures, len(picks), R / f"pics/{out}.png"); print("lowest skin of the foot, mm:", end=" ")
v = np.vstack([stage.made["hide"][0], stage.made["claws"][0]]); w = np.vstack([stage.w["hide"], stage.w["claws"]]); near = (v[:, 1] > 0) & (v[:, 2] < .25) & (np.abs(v[:, 0]) < .6)
for k in range(0, 36, 2): print(f"{k}:{1000 * stage.poser.places(v[near], w[near], q[k])[:, 2].min():.0f}", end=" ")
print(); stage.renderer.close()
