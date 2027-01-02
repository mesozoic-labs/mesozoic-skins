"""Takes the tables of the form out of the checked evidence and lays them out for adult.json. Run by adult_make.py."""
import json
from pathlib import Path

import numpy as np

R = json.loads(Path("/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/evidence.json").read_text())["recommendation"]
H = R["head"]


def mm(x, digits=0):
    out = np.round(1000 * np.array(x, float), digits)
    return out.astype(int).tolist() if digits == 0 else out.tolist()


def stations():
    """Upright cuts from the tail tip to the head: x, top, bottom, half width, height of the widest place, in mm."""
    rows = [r[:5] for r in R["body_stations"]["rows"]] + [r[:5] for r in R["neck"]["same_neck_cut_upright"]["rows"]]
    rows = [mm(r) for r in sorted(rows)]
    for r in rows:
        r[2], r[4] = BOTTOM.get(r[0], r[2]), WIDEST.get(r[0], r[4])
    return rows


#: From the tail tip the lower edge runs level to x -1250 and then rises at once by 1 in 5. My own number, inside of the range
#: of the evidence, lets it curve evenly.
BOTTOM = {-1250: 1448}
#: The height of the widest place jumps by 158 mm between two stations of the evidence. These values of the lead, which
#: the training model has too, lead over evenly.
WIDEST = {-290: 1664, -140: 1652, 0: 1634, 140: 1603, 280: 1561, 400: 1528, 520: 1512, 640: 1518}


def limb_slices():
    """Rows of the share of the way between the joints, front, rear, inner and outer distance of the skin in mm."""
    out = {}
    for name in ("thigh", "shank", "metatarsus", "upper_arm", "forearm"):
        out[name] = [[r[0], *mm(r[4:8])] for r in R["limb_slices"][name]["rows"]]
    return out


#: The roof of the head under the crests, from the inner foot of a crest to the side of the head: my own, between the
#: evidence's points at the foot of the crest on both sides. Over the eye it leads evenly to the wider back of the head.
UNDER_THE_CREST = {
    280: [[47, 296], [66, 299], [79, 297], [84, 290], [82, 278]],
    255: [[49, 298], [72, 300], [86, 297], [91, 289], [89, 276]],
    230: [[51, 299], [74, 301], [90, 297], [94, 288], [92, 274]],
    205: [[53, 300], [76, 301], [92, 297], [96, 288], [95, 272]],
    180: [[53, 299], [76, 300], [92, 297], [97, 288], [98, 270]],
    160: [[62, 301], [85, 302], [97, 298], [102, 289], [104, 272]],
    140: [[78, 306], [99, 308], [109, 304], [113, 294], [115.5, 278]],
}


def head_cuts():
    """Rows of the skin of the head in the frame of the head, x from the snout to the neck: five lines of places (y, z)
    one after the other, from the middle of the roof to its edge, down to the widest place of lip or cheek, to the line
    of the lips, to the lower edge of the jaw and to the middle of the throat."""
    upper = {int(k): [list(map(float, p)) for p in v] for k, v in H["sections_skin_upper"].items()}
    lower = {int(k): [list(map(float, p)) for p in v] for k, v in H["sections_skin_lower_jaw"].items()}
    # The chin: deeper than the evidence has it (13 mm at x 625), so that the tip of the second upper tooth finds room.
    lower[656] = [[4, 59], [3.5, 57.5], [2.5, 56.5], [1.2, 56], [0, 56]]
    lower[650] = [[16, 59], [17, 50], [15, 39], [9, 31], [0, 28]]
    lower[640] = [[34, 58], [34, 48], [32, 31], [22, 19], [0, 13]]
    lower[625] = [[45, 58], [46, 48], [44, 26], [31, 9], [0, 2]]
    lower[605] = [[55, 59], [56, 49], [53, 28], [43, 8], [20, -8], [9, -11], [0, -12]]
    # The nape rises evenly behind the eyes, and the skin that the mesh gets here lies 4 mm lower than the cut.
    upper[90][:3] = [[0, 321], [59, 325], [107, 314]]
    upper[65][:3] = [[0, 349], [64, 351], [103, 314]]
    # The finished skin rounds these corners off by 2 to 5 mm, and the bone under them would come through.
    for x, i, place in ((605, 4, [30.5, 164]), (585, 3, [24.5, 189]), (565, 3, [29.5, 198]), (540, 3, [34.5, 209]), (370, 4, [66.5, 235]), (180, 7, [101, 252]), (115, 2, [134, 311])):
        upper[x][i] = place
    rows = []
    for x in sorted(upper, reverse=True):
        p = upper[x]
        if x == -45:  # Here the neck begins, one closed line.
            roof, side, lip, jaw, under = p[:3], p[2:7], p[6:8], p[7:10], p[9:]
        else:
            q = lower[x]
            if x in UNDER_THE_CREST:
                new = UNDER_THE_CREST[x]
                p = [p[0], *new, *[a for a in p if a[1] < new[-1][1] - 12 and a[0] > 60]]
                edge = 4
            else:
                edge = 1 if x >= 460 else 2
                if x == 160:
                    edge = 2
                if x in (140, 115):
                    edge = 2
                if x in (90, 65, 40):
                    edge = 2
                if x == 10:
                    edge = 2
            low = [i for i, a in enumerate(p) if a[1] < 130]
            wide = max(low, key=lambda i: (p[i][0], -abs(p[i][1] - 80)))
            end = [(p[-1][0] + q[0][0]) / 2, (p[-1][1] + q[0][1]) / 2]
            if x < 262:  # Cheek and lower jaw are one skin here. The small step between their tables is smoothed.
                under_edge = [a for a in q[1:]]
                end = [(p[-1][0] + q[1][0]) / 2 + 1, (p[-1][1] + q[1][1]) / 2]
                q = [end, *under_edge[1:]]
            p = [*p[:-1], end]
            q = [end, *q[1:]]
            corner = len(q) - 3 if len(q) > 5 else len(q) - 2
            roof, side, lip = p[: edge + 1], p[edge : wide + 1], p[wide:]
            jaw, under = q[: corner + 1], q[corner:]
        rows.append({"x": x, "roof": roof, "side": side, "lip": lip, "jaw": jaw, "throat": under})
    return rows


def teeth(name):
    """x, y and height of the bone's edge, length and width of the base, the way from there to the tip of the full-grown
    tooth, and by how many degrees its outer face is turned forward."""
    rows = []
    for r in R["teeth"][name]:
        _, x, y, z, long, wide, _, grown, _, _, tip, _, turned, _ = r
        way = (np.array(tip) - (x, y, z)) / grown
        rows.append([x, y, z, long, wide, *np.round(way, 1).tolist(), turned])
    return rows


def grown(name):
    return [r[7] for r in R["teeth"][name]]


#: Mm by which the flesh round the bones stays lower still on the outer side, behind and in front, where the thickest muscles and the
#: heel tendon lie on it: by share of the way between the joints.
ABOVE_THE_BONE_FLESH = {
    "shank": {0.12: (3, 0), 0.25: (9, 0), 0.4: (12, 0), 0.5: (12, 0), 0.6: (10, 5), 0.7: (8, 7), 0.8: (5, 8), 0.9: (0, 6)},
    "metatarsus": {0.25: (0, 8), 0.5: (0, 9)},
    "upper_arm": {0: (4, 0), 0.25: (9, 0), 0.5: (9, 0), 1: (4, 0)},
    "forearm": {0: (7, 0), 0.25: (13, 0, 2), 0.5: (11, 0, 9), 0.75: (3, 0, 6), 1: (1, 5, 0)},
}


def limbs():
    """Rows for limbs.limb(): share of the way, middle to the front and outward, half width, behind and in front. A first
    and a last row lie hidden in the parts beside it."""
    ends = {"thigh": (-0.2, 1.12, 60), "shank": (-0.1, 1.08, 40), "metatarsus": (-0.15, 1.06, 30),
            "upper_arm": (-0.2, 1.12, 40), "forearm": (-0.12, 1.1, 20)}
    joints = {"thigh": ("hip", "knee"), "shank": ("knee", "ankle"), "metatarsus": ("ankle", "toes"),
              "upper_arm": ("shoulder", "elbow"), "forearm": ("elbow", "wrist")}
    out = {}
    lower = {"thigh": 8, "shank": 5, "metatarsus": 2, "upper_arm": 3, "forearm": 2}  # Room for the muscles that lie on top.
    for name, rows in limb_slices().items():
        less, own = lower[name], ABOVE_THE_BONE_FLESH.get(name, {})
        rows = [[at, 0, (outer - less - inner) / 2, (outer - less + inner) / 2, rear - less, front - less] for at, front, rear, inner, outer in rows]
        for r in rows:
            out_less, rear_less, front_less = (*own.get(r[0], (0, 0)), 0)[:3]
            r[2:] = r[2] - out_less / 2, r[3] - out_less / 2, r[4] - rear_less, r[5] - front_less
        first, last, blend = ends[name]
        a, b = ([share, 0, r[2], *(round(0.55 * k, 1) for k in r[3:])] for share, r in ((first, rows[0]), (last, rows[-1])))
        out[name] = {"from": joints[name][0], "to": joints[name][1], "blend": blend, "rows": [a, *rows, b]}
    return out


def toes():
    made = {}
    for name in ("II", "III", "IV", "I"):
        rows = R["toes_and_fingers_flesh"]["toes"][name]
        made[name] = {"joints": [mm(r["centre"]) for r in rows], "half": mm([r["half_width"] for r in rows], 1), "above": mm([r["above"] for r in rows], 1)}
    return made


def fingers():
    made = {}
    for name in ("I", "II", "III"):
        rows = R["toes_and_fingers_flesh"]["fingers"][name]
        made[name] = {"joints": [mm(r["centre"]) for r in rows], "half": mm([r["half_width"] for r in rows], 1), "high": mm([r["half_height"] for r in rows], 1)}
    return made


def pads():
    """x, y, half axes along and across, direction, height and blend of each pad."""
    out = []
    for r in R["feet_on_the_ground"]["pads"]["rows"]:
        name, _, x, y, long, wide, _, turn = r
        heel = name == "IV_1"
        out.append([round(1000 * x), round(1000 * y), round(long / 1.91, 1), round(wide / 1.91, 1), turn, 58 if heel else 27, 40 if heel else 18])
    return out


if __name__ == "__main__":
    for r in head_cuts():
        print(r)
