"""Add a drawn web between the arm bases to a scratch clone (tested recipe). usage: rehearse_web.py CLONE"""
import pathlib, sys
clone = pathlib.Path(sys.argv[1]); assert "scratchpad/maps/keuppia" in str(clone.resolve())
SU = clone / "examples/keuppia_levante/surface.py"; s = SU.read_text()
def sub(old, new):
    global s
    assert s.count(old) == 1, old; s = s.replace(old, new)
sub("\ndef add_integument(", '''
def home_frames(root):
    """Position in mm and rotation of every body in the resting pose. All eulers of the generator turn about z."""
    frames = {}

    def walk(parent, origin, turn):
        for body in parent.findall("body"):
            at = origin + turn @ (1000 * np.fromstring(body.get("pos", "0 0 0"), sep=" "))
            yaw = float(body.get("euler", "0 0 0").split()[2])
            here = turn @ np.array([[cos(yaw), -sin(yaw), 0], [sin(yaw), cos(yaw), 0], [0, 0, 1]])
            frames[body.attrib["name"]] = at, here
            walk(body, at, here)

    walk(root.find("worldbody"), np.zeros(3), np.eye(3))
    return frames


def bind_point(builder, frames, target, weights):
    """The bind position whose blended bones carry a point to target. SkinBuilder binds every bone unrotated."""
    turn, shift = np.zeros((3, 3)), np.zeros(3)
    for bone, weight in weights.items():
        at, here = frames[bone]
        turn += weight * here
        shift += weight * (at - here @ builder.bind_positions[bone])
    return np.linalg.solve(turn, target - shift)


def web(builder, root, count, link_length, middle=16.0, corner=34.0, columns=13, rows=12):
    """A thin sheet between neighbouring arm bases, bound to both arms. Drawn only."""
    frames = home_frames(root)
    around = sorted(range(8), key=lambda arm: np.arctan2(*frames[f"arm{arm}_0"][1][[1, 0], 0]))
    surface = builder.surface("web", "mantle")

    def on_arm(arm, s):
        i = min(max(int(s // link_length), 0), count - 1)
        at, here = frames[f"arm{arm}_{i}"]
        return at + here @ np.array([s - i * link_length, 0, 0])

    for a, b in zip(around, around[1:] + around[:1]):
        for side in (1, -1):
            first = len(surface.vertices)
            for t in np.linspace(0, 1, columns):
                reach = middle + (corner - middle) * (2 * t - 1) ** 2
                for u in np.linspace(0, 1, rows):
                    s = -6 + u * (reach + 6)
                    target = (1 - t) * on_arm(a, s) + t * on_arm(b, s) + np.array([0, 0, side * 0.35 * (1 - u**8)])
                    weights = {bone: (1 - t) * w for bone, w in arm_weights(s, a, count, link_length).items()}
                    for bone, w in arm_weights(s, b, count, link_length).items():
                        weights[bone] = weights.get(bone, 0) + t * w
                    builder.add_point(surface, bind_point(builder, frames, target, weights), weights, 0.55)
            for i in range(columns - 1):
                for j in range(rows - 1):
                    p = first + i * rows + j
                    q = (p, p + rows, p + rows + 1, p + 1)[::side]
                    surface.faces.extend(((q[0], q[1], q[2]), (q[0], q[2], q[3])))


def add_integument(''')
sub("    for layer in builder.layers.values():\n", "    web(builder, root, links, link_length)\n    for layer in builder.layers.values():\n"); SU.write_text(s)
