"""Cut the finished skin into pieces that lie flat, and lay these out in its two images.

One image holds the mantle, the head and the funnel, the other one the arms with the web between them. They meet in a
ring behind the bases of the arms, where the skin runs straight. Both faces of the web lie in the same image and so in
the same mesh, because light only soaks through where it finds the other face. The cuts run where few people look: along
both sides of the belly, on top of the funnel, along the feet of the suckers and through the middle of the web. MuJoCo
works out the light on both sides of a cut by itself, so no cut runs along a round edge.
"""

import numpy as np

import adult
import animal
import body
import funnel
import skeleton
from sculptkit import atlas

#: The two images meet at this x, in mm. No point farther behind belongs to an arm.
RING = -3.0
#: The pieces of the first image and how many pixels to a millimeter each of them gets against the others. Hardly any
#: light falls into the pocket behind the edge of the mantle and into the funnel, and the eyeballs hide their sockets.
BODY = {
    "back": 1.0, "belly": 0.8, "throat": 0.8, "funnel": 1.0, "funnel_top": 0.6, "funnel_inside": 0.5, "pocket": 0.4,
    "left_socket": 0.2, "right_socket": 0.2,
}  # fmt: skip
#: The pieces of each arm in the second image: its base with half of the web on both sides, the rest of its back, the
#: strip between the suckers, and the side toward the mouth of the web between it and the next arm. The mouth is a piece
#: of its own.
ARM = {"base": 1.25, "far": 1.0, "suckers": 0.7, "web": 1.0}
MOUTH = 1.0
#: The strip between the suckers ends so many degrees below the sides of an arm. There the feet of the suckers hide the
#: cut. The base of an arm goes over into the rest this far from the mouth, and reaches so far round the edge of the
#: web. The mouth goes so far from the axis of the body, in mm.
STRIP, BASE, AROUND, ROUND = 48.0, 62.0, 3.0, 7.5
#: From the middle of the belly the piece there reaches this many degrees to both sides, and round the end of the mantle
#: so many mm up. What lies under the head is a little wider, and the piece on top of the funnel so wide.
BELLY, END, THROAT, TOP = 34.0, 6.0, 48.0, 42.0
#: The cuts behind the edge of the mantle, behind the lids and behind the edge of the funnel lie so many mm deep.
POCKET, LIDS, BORE = 2.5, 0.4, 2.0


def _body(p):
    """The piece of BODY that some triangles behind the arms lie in, from their middles."""
    names = list(BODY)
    x, _, z = p.T
    ahead, angle = body.beside_edge(p)
    closed, lifted = body.outline(p)
    _, wall, _ = body.opened(p, closed, lifted)
    mantle = (ahead < 0) & (closed > -0.7) | (np.abs(wall) < 0.3)
    out = np.zeros(len(p), int)
    end = -adult.value("size", "rear_to_mouth")
    out[mantle & ((angle < BELLY) | ((x < end + 4) & (z < END)))] = names.index("belly")
    out[~mantle & (angle < THROAT)] = names.index("throat")
    out[(ahead < -POCKET) & (closed < -0.7) & (angle < body.ENDS[1] + 6)] = names.index("pocket")
    # The funnel hangs under the head and lies against it with its top.
    along, left, above = funnel.beside(p)
    off, turn = funnel.outside(p), np.rad2deg(np.arctan2(np.abs(left), above))
    tube = ((p > funnel.BOX[0]) & (p < funnel.BOX[1] + (0, 0, 4))).all(1) & (off < 0.28) & (ahead > -POCKET)
    out[tube] = names.index("funnel")
    out[tube & (turn < TOP)] = names.index("funnel_top")
    out[tube & (off < -0.45) & (along < funnel.line()[-1] - BORE)] = names.index("funnel_inside")
    deep = 0.5 * adult.value("eye", "ball") - body.from_eye(p)
    for side, name in ((1, "left_socket"), (-1, "right_socket")):
        out[(deep > LIDS) & (p[:, 1] * side > 0)] = names.index(name)
    return out


def _arms(p, part, far, turn):
    """The piece that some triangles of arms, web and mouth lie in, from their middles, the number of their arm, how far
    along it they lie and at which angle round it: one after the other as in ARM for each arm, and a last one for the
    mouth."""
    count = len(ARM)
    piece = np.where(far < BASE, 0, 1)
    off, left, _ = animal.field().web.beside(p)
    within = (off < 0) & (left > AROUND)
    piece[within] = 3
    piece[np.sin(turn) < -np.sin(np.deg2rad(STRIP))] = 2
    # The side of an arm looks to the next one.
    arm = np.where(within & (piece == 3) & (np.cos(turn) < 0), part - 1, part) % len(skeleton.ARMS)
    return np.where(np.hypot(p[:, 1], p[:, 2]) < ROUND, count * len(skeleton.ARMS), count * arm + piece)


def cut(hide):
    """The two parts of the skin: {name: (its triangles, the piece that each of them lies in, its share of the pixels)}.
    hide holds the arrays of animal.Skin."""
    v, f = hide["v"], hide["f"]
    p = v[f].mean(1)
    behind = p[:, 0] < RING
    label = _body(p[behind])
    out = {"body": (f[behind], label, np.array(list(BODY.values()))[label])}
    front = f[~behind]
    part = np.sort(hide["part"][front], axis=1)
    part = np.where(part[:, 1] < 0, part[:, 2], part[:, 1])
    # The mean of three angles, wherever the counting begins.
    way = np.exp(1j * hide["turn"][front]).mean(1)
    label = _arms(p[~behind], part, hide["far"][front].mean(1), np.angle(way))
    dense = np.append(np.tile(list(ARM.values()), len(skeleton.ARMS)), MOUTH)
    out["arms"] = front, label, dense[label]
    return out


def flat(v, f, label, share, margin=0.002, least=0.4, iterations=12):
    """UVs for the corners of the triangles f, and the piece each of them lies in at last."""
    used, corner = np.unique(f, return_inverse=True)
    corner = corner.reshape(-1, 3)
    for rounds in (6, 0):
        label = atlas.tidy(corner, label, len(used), smallest=60, share=0.03)
        if rounds:
            label = atlas.straighten(corner, label, len(used), rounds=rounds)
    return atlas.unwrap(v[used] / 1000, corner, label, share, margin, least, iterations), label
