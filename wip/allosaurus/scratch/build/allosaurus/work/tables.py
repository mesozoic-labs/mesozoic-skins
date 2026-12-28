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
    return [mm(r) for r in sorted(rows)]


def limb_slices():
    """Rows of the share of the way between the joints, front, rear, inner and outer distance of the skin in mm."""
    out = {}
    for name in ("thigh", "shank", "metatarsus", "upper_arm", "forearm"):
        out[name] = [[r[0], *mm(r[4:8])] for r in R["limb_slices"][name]["rows"]]
    return out


#: The roof of the head under the crests, from the inner foot of a crest to the side of the head: my own, between the
#: evidence's points at the foot of the crest on both sides.
UNDER_THE_CREST = {
    280: [[47, 296], [66, 299], [79, 297], [84, 290], [82, 278]],
    255: [[49, 298], [72, 300], [86, 297], [91, 289], [89, 276]],
    230: [[51, 299], [74, 301], [90, 297], [94, 288], [92, 274]],
    205: [[53, 300], [76, 301], [92, 297], [96, 288], [95, 272]],
    180: [[53, 299], [76, 300], [92, 297], [97, 288], [98, 270]],
}


def head_cuts():
    """Rows of the skin of the head in the frame of the head, x from the snout to the neck: five lines of places (y, z)
    one after the other, from the middle of the roof to its edge, down to the widest place of lip or cheek, to the line
    of the lips, to the lower edge of the jaw and to the middle of the throat."""
    upper = {int(k): [list(map(float, p)) for p in v] for k, v in H["sections_skin_upper"].items()}
    lower = {int(k): [list(map(float, p)) for p in v] for k, v in H["sections_skin_lower_jaw"].items()}
    lower[650] = [[16, 59], [17, 50], [14, 41], [8, 36], [0, 34]]
    lower[656] = [[4, 59], [3.5, 57.5], [2.5, 56.5], [1.2, 56], [0, 56]]
    lower[640] = [[34, 58], [34, 48], [31, 35], [22, 27], [0, 23]]
    lower[625] = [[45, 58], [46, 48], [43, 30], [29, 18], [0, 13]]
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
                edge = 1 if x >= 460 or x == 160 else 2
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


if __name__ == "__main__":
    for r in head_cuts():
        print(r)
