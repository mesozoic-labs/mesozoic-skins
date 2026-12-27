"""The scanned skeleton in the standing pose, in the millimeters of the sculpt.

bones.npz holds the bones and replicas of the mounted skeleton NHMUK PV R36730 in this pose: 178 meshes, some of them
with several bones that touch, and a plain sheet for plate 14 after the largest plate of USNM 4934. What was changed and
what is a replica stands under about in adult.json. One limb of each pair is stored, as the left one. The right one is
its mirror image. No number in adult.json moves a bone.
"""

import json
from functools import cache
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree

LIMBS = ("femur", "foot", "forearm", "hand", "humerus", "scapula", "shin")


@cache
def standing():
    """{name: (vertices, triangles)} of all bones."""
    with np.load(Path(__file__).resolve().parent / "bones.npz", allow_pickle=False) as stored:
        d = dict(stored)
    v = np.split(d["low"] + d["v"].astype(float) / 65535 * d["size"], np.cumsum(d["bone_v"])[:-1])
    f = np.split(d["f"].astype(int), np.cumsum(d["bone_f"])[:-1])
    out = dict(zip(json.loads(str(d["names"])), zip(v, f)))
    for name in LIMBS:
        v, f = out[name + "_L"]
        out[name + "_R"] = v * (1, -1, 1), f[:, ::-1]
    return out


def points(v, f, apart):
    """Places spread over the triangles of a bone, about apart mm from each other."""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    longest = np.max([np.linalg.norm(p - q, axis=1) for p, q in ((a, b), (b, c), (c, a))], axis=0)
    out = [v]
    for count in np.unique(np.ceil(longest / apart).astype(int)):
        if count > 1:
            use = np.ceil(longest / apart).astype(int) == count
            i, j = np.array([(i, j) for i in range(count + 1) for j in range(count + 1 - i)]).T / count
            some = a[use, None] + i[:, None] * (b - a)[use, None] + j[:, None] * (c - a)[use, None]
            out.append(some.reshape(-1, 3))
    return np.vstack(out)


def straight(name, frame):
    """The skull or the lower jaw set straight on the midline, in the frame of the head.

    Both are replicas of a skull that was found in loose pieces, and are bent sideways by a few mm. The middle between
    their two sides is followed from the beak to the rear end and moved to the midline.
    """
    v, f = standing()[name]
    v = frame.back(v)
    p = points(v, f, 3.0)
    at = np.arange(p[:, 0].min() + 12, p[:, 0].max() - 8, 8.0)
    near = [p[np.abs(p[:, 0] - x) < 8, 1] for x in at]
    middle = np.array([(y.min() + y.max()) / 2 for y in near])
    use = np.abs(middle - np.median(middle)) < 9  # A thin splinter stands out behind one ear.
    off = np.polynomial.Polynomial.fit(at[use], middle[use], 4)
    return v - np.outer(off(np.clip(v[:, 0], at[use][0], at[use][-1])), (0, 1, 0)), f


def _away(distance, spacing):
    """The true distance in mm to a body for all places outside it, from distances that hold only near its surface."""
    far, near = distance_transform_edt(distance > 0, return_indices=True)
    return spacing * far.astype(np.float32) + distance[tuple(near)]


def wrapped(places, low, high, spacing, reach, blur):
    """Skin drawn tight over bones: a grid of distances to it, in which every opening is closed that a ball of radius
    reach cannot enter. blur mm smooth away what thick skin does not show. The bones count on both sides.

    low and high are the corners of the left half of the grid. Returns this half, once for the skin and once for the
    bones themselves.
    """
    margin = int(np.ceil((reach + 3 * blur) / spacing)) + 2
    shape = np.round((np.array(high, float) - low) / spacing).astype(int) + 1
    axes = [a + spacing * np.arange(-margin, n + margin) for a, n in zip(low, shape)]
    grid = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
    both, far = cKDTree(np.vstack([places, places * (1, -1, 1)])), 3 * reach
    bone = both.query(grid.reshape(-1, 3), workers=2, distance_upper_bound=far)[0]
    bone = np.minimum(bone, far).reshape(grid.shape[:3]).astype(np.float32)
    # The bones grow by reach on all sides and the body that they make shrinks by the same amount again.
    skin = reach - _away(reach - bone, spacing)
    inner = tuple(slice(margin, margin + n) for n in shape)
    return gaussian_filter(skin, blur / spacing)[inner], bone[inner]
