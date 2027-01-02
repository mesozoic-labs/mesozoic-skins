"""look.py NAME POSE ... : pictures of the animal in poses of POSES below, drawn by MuJoCo. Weights come fresh from rigging.py."""
import sys, time
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from bench import *
from PIL import Image, ImageDraw


class Stage:
    """Draws meshes with MuJoCo's renderer: smooth shading, soft light, no textures."""
    def __init__(self, size=(960, 540)):
        from quickpack import pack
        self.size = size
        t = time.time(); made, shares = form(); self.bones = skeleton.bodies()
        self.w = rigging.weights(made, shares, self.bones); self.made = made
        print(f"weights {time.time() - t:.1f} s")
        loaded = {n: __import__("dataclasses").replace(b, mass=b.mass or 1.0, size=(.1, .1, .1)) for n, b in self.bones.items()}
        self.model = pack(R / "build/look", "allosaurus_fragilis", loaded, {n: (*made[n], self.w[n], COLORS[n]) for n in MESHES})
        self.data = mujoco.MjData(self.model); self.poser = Poser(self.bones)
        self.model.vis.global_.offwidth, self.model.vis.global_.offheight = 1920, 1080
        self.renderer = mujoco.Renderer(self.model, size[1], size[0], max_geom=2000)

    def shot(self, q, target, distance, azimuth, elevation, fovy=20):
        self.data.qpos[:] = q; mujoco.mj_forward(self.model, self.data)
        camera = mujoco.MjvCamera(); camera.lookat[:] = target; camera.distance = distance
        camera.azimuth, camera.elevation = azimuth + 180, -elevation
        self.model.vis.global_.fovy = fovy
        self.renderer.update_scene(self.data, camera=camera)
        return Image.fromarray(self.renderer.render())


def page(pictures, columns, path):
    w, h = pictures[0][1].size; sheet = Image.new("RGB", (columns * w, -(-len(pictures) // columns) * h))
    d = ImageDraw.Draw(sheet)
    for i, (label, im) in enumerate(pictures):
        x, y = i % columns * w, i // columns * h; sheet.paste(im, (x, y)); d.text((x + 8, y + 6), label, fill=(0, 0, 0), font_size=18)
    sheet.save(path)


L = lambda **k: {f"left_{n}": x for n, x in k.items()}
POSES = {
    "leg": [("swing -58, knee 75", L(thigh_swing=-58, shin_knee=75), (.25, .1, 1.25), 7.5, (90, 35)), ("swing -30, knee 45", L(thigh_swing=-30, shin_knee=45), (.25, .1, 1.25), 7.5, (90, 35)),
            ("swing 25", L(thigh_swing=25), (.1, .1, 1.15), 7.5, (90, 140)), ("swing 65, knee 40", L(thigh_swing=65, shin_knee=40), (-.1, .1, 1.15), 7.5, (90, 140)),
            ("knee 84, ankle -80", L(shin_knee=84, foot_ankle=-80), (.1, .1, .9), 6, (90, 140)), ("knee -45, ankle 32", L(shin_knee=-45, foot_ankle=32), (.1, .1, .8), 6, (90, 35)),
            ("spread 23.8", L(thigh_spread=23.8), (.1, .1, 1.1), 7, (15, 160)), ("spread -11", L(thigh_spread=-11), (.1, .1, 1.1), 7, (15, 160)), ("turn 26", L(thigh_turn=26), (.1, .1, 1.1), 7, (90, 20)), ("turn -30", L(thigh_turn=-30), (.1, .1, 1.1), 7, (90, 20))],
    "kneeback": [("rest", {}, (.1, .2, 1.05), 2.6, (90, 140)), ("swing 25", L(thigh_swing=25), (.0, .2, 1.05), 2.6, (90, 140)), ("swing -30, knee 45", L(thigh_swing=-30, shin_knee=45), (.35, .2, 1.1), 3, (90, 35)), ("swing -58, knee 75", L(thigh_swing=-58, shin_knee=75), (.5, .2, 1.3), 3, (90, 35))],
    "groin": [("walk", {"left_thigh_swing": -12, "right_thigh_swing": 22, "left_shin_knee": -15, "right_shin_knee": 10}, (.2, 0, 1.05), 3.2, ((60, -35), (130, -30))), ("swing -30, knee 45", L(thigh_swing=-30, shin_knee=45), (.25, 0, 1.05), 3.2, ((60, -35), (20, -15))),
              ("turn -30", L(thigh_turn=-30), (.25, 0, 1.05), 3.2, ((60, -35), (20, -15))), ("swing -58, knee 75", L(thigh_swing=-58, shin_knee=75), (.35, 0, 1.1), 3.2, ((60, -35), (20, -15)))],
    "both": [("both -28, knee 50", {"thigh_swing": -28, "shin_knee": 50}, (.1, 0, 1.0), 5, (90, 30, 150)), ("both -50, knee 60", {"thigh_swing": -50, "shin_knee": 60}, (.2, 0, 1.1), 5, (90, 30, 150)), ("turn -30", L(thigh_turn=-30), (.2, 0, 1.0), 4, (60, 20, 90)), ("step", {"left_thigh_swing": -12, "right_thigh_swing": 22, "left_shin_knee": -15, "right_shin_knee": 10}, (.1, 0, 1.0), 4, (90, 40, 140)), ("spread -11", L(thigh_spread=-11), (.2, 0, 1.0), 4, (60, 20, 150)), ("-30, knee 45", L(thigh_swing=-30, shin_knee=45), (.2, 0, 1.05), 4, (60, 20, 140))],
    "jaw": [(f"jaw {x}", {"jaw_open": x}, (2.47, 0, 1.95), 4.6, (90, 35)) for x in (0, 8, 28, 55)],
    "neck": [("down as in feeding", {"neck_2_pitch": 29.9, "neck_3_pitch": 13.3, "neck_4_pitch": 3, "neck_5_pitch": -2.5, "skull_pitch": -5.5, "jaw_open": 18}, (1.9, 0, 1.55), 7, (90, 35)),
             ("up as in the threat", {"neck_2_pitch": -6.3, "neck_3_pitch": -2.4, "neck_4_pitch": -1.3, "skull_pitch": 5.2, "jaw_open": 55}, (2.1, 0, 1.9), 7, (90, 35)),
             ("drawn back", {"neck_2_pitch": -8, "neck_3_pitch": 3.4, "neck_4_pitch": 10.7, "neck_5_pitch": 5.6, "jaw_open": 35}, (2.1, 0, 1.9), 7, (90, 35)),
             ("looking back", {"neck_1_yaw": 8.8, "neck_2_yaw": 19.9, "neck_3_yaw": 22.1, "neck_4_yaw": 22.1, "neck_5_yaw": 8.8, "skull_yaw": 13.3, "neck_2_pitch": 3.7, "neck_3_pitch": -2.2, "neck_4_pitch": -7.7, "neck_5_pitch": -3.5, "skull_pitch": 11}, (1.7, .2, 1.85), 7, (90, 0)),
             ("all up", {"neck_2_pitch": -8, "neck_3_pitch": -15.1, "neck_4_pitch": -22.8, "neck_5_pitch": -9.9}, (1.9, 0, 2.1), 7, (90, 35)),
             ("skull down 45", {"skull_pitch": 45}, (2.3, 0, 1.9), 5.5, (90, 35))],
    "arm": [("back 57", L(upper_arm_swing=57), (1.15, .2, 1.2), 4.5, (90, 30)), ("ahead -21", L(upper_arm_swing=-21), (1.2, .2, 1.2), 4.5, (90, 30)), ("out 45", L(upper_arm_spread=45), (1.15, .3, 1.25), 4.5, (90, 20)),
            ("striking", L(upper_arm_swing=-5, forearm_elbow=31, finger_1_curl=-60, claw_1_curl=-37, finger_2_curl=-45, middle_2_curl=-42, claw_2_curl=-32, finger_3_curl=-45, middle_3_curl=-42, claw_3_curl=-32), (1.2, .2, 1.1), 3.6, (90, 20)),
            ("folded, closed", L(upper_arm_swing=20, forearm_elbow=-22, hand_wrist=-20, finger_1_curl=12, claw_1_curl=38, finger_2_curl=18, middle_2_curl=21, claw_2_curl=49, finger_3_curl=12, middle_3_curl=37, claw_3_curl=65), (1.15, .2, 1.15), 3.6, (90, 20)),
            ("elbow 52, wrist 40", L(forearm_elbow=52, hand_wrist=40), (1.15, .2, 1.15), 3.6, (90, 20))],
    "foot": [("push-off", L(toe_2_bend=-28, toe_3_bend=-28, toe_4_bend=-28, tip_2_bend=-8, tip_3_bend=-8, tip_4_bend=-8), (.1, .19, .15), 2.2, (90, 150)), ("closed 50", L(toe_2_bend=50, toe_3_bend=50, toe_4_bend=50, tip_2_bend=5, tip_3_bend=5, tip_4_bend=5), (.1, .19, .15), 2.2, (90, 150)),
             ("closed 30 and 25", L(toe_2_bend=30, toe_3_bend=30, toe_4_bend=30, tip_2_bend=25, tip_3_bend=25, tip_4_bend=25), (.1, .19, .15), 2.2, (90, 150)), ("bend 87", L(toe_2_bend=87, toe_3_bend=87, toe_4_bend=87), (.1, .19, .15), 2.2, (90, 150)),
             ("tips 45", L(tip_2_bend=45, tip_3_bend=45, tip_4_bend=45), (.15, .19, .1), 2.2, (90, 20)), ("toes closed sideways", L(toe_2_turn=14, toe_4_turn=-14), (.15, .19, .1), 2.2, (90, 20))],
}
if __name__ == "__main__":
    stage = Stage((800, 560)); out = []
    for label, turns, target, distance, ways in POSES[sys.argv[2]]:
        for way in ways:
            way, up = way if isinstance(way, tuple) else (way, 4)
            q = stage.poser.q(turns); q[2] += 1.5 * (up < 0)  # Seen from below the floor must not be in the way.
            out.append((f"{label} from {way}", stage.shot(q, np.array(target) + (0, 0, 1.5 * (up < 0)), distance, way, up)))
    page(out, 6 if sys.argv[2] == "both" else 4, R / f"pics/{sys.argv[1]}.png"); stage.renderer.close()
