"""Legs and feet that carry a heavy animal: flesh along the long bones, and the column of a foot with toes and hooves.

A leg is sculpted on the animal itself, on the left side, in mm. A foot stands in a level frame of its own (h, a Frame
laid on the field): x forward along the middle toe, y outward and z up from the ground. A digit is a dictionary: tip,
the x and y of the front edge of its hoof, turn, by how many degrees it points outward, and width, length and height of
its hoof. rise and reach say how high and how far back the flesh of the toe goes, 1 for a main toe. tops has rows of a
distance behind the tip and how high the hoof stands over the ground there, so that it just covers the bone.

Column and toes run on a little below the ground. When everything is laid, Field.floor() cuts them flat. hoof() does
that by itself, at the ground of the animal. A digit that hangs over the ground gets a frame of its own that stands so
much higher, and the field of its hoof one more floor() at that height.

The small lengths in here fit a hind foot that is 55 cm long. size makes them larger or smaller with the foot: it is 0.5
for one that is half as long.
"""

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d

from .field import Field
from .folding import rings


class Shaft:
    """Places round a bone: a share of the way along it, then mm to the front of it and mm outward.

    start and end are its joints. out says roughly which way is outward. Front and outward stand square to the bone. One
    that lies level has no front.
    """

    def __init__(self, start, end, out=(0, 1, 0)):
        self.start, self.end = np.asarray(start, float), np.asarray(end, float)
        along = (self.end - self.start) / np.linalg.norm(self.end - self.start)
        self.along = along
        self.front = np.cross(np.asarray(out, float), along)
        if not self.front[0]:
            raise ValueError(f"The bone from {start} to {end} has no front")
        self.front *= np.sign(self.front[0]) / np.linalg.norm(self.front)
        self.out = np.cross(along, self.front)
        self.out *= np.sign(self.out[1]) / np.linalg.norm(self.out)

    def __call__(self, share, front=0.0, out=0.0):
        return self.start + share * (self.end - self.start) + front * self.front + out * self.out

    def path(self, rows):
        """The places of several such rows: share, mm to the front and mm outward."""
        return np.array([self(*row) for row in rows])


def limb(f, start, end, rows, blend):
    """The flesh round one long bone between two joints.

    Each row is a section: the share of the way along the bone, how far its middle lies in front of the bone and outside
    it, half its width, and its thickness behind and in front of that middle. Keep the middles close to the bone and
    shape the limb with the two thicknesses. Where the line of the middles bends more sharply than the sections are
    thick, ribs appear on its inner side.

    Let the rows run on past both joints, from a share below 0 to one above 1. Otherwise a slit stays open in the bend.
    Make the first and the last about half as thick, so that the ends lie hidden in what comes next.
    """
    rows = np.array(rows, float)
    path, sections = Shaft(start, end).path(rows[:, :3]), np.column_stack([rows[:, 3:], np.full(len(rows), 2.2)])
    f.sweep(path[::-1], sections[::-1], blend=blend)


def relief(f, raised, furrows, joint, reach):
    """Muscles, tendons and bony edges below elbow and knee that show through the skin, and the furrows between them.

    Each part names the two joints of its bone (bone), shares of the way between them (along) and the direction in which
    it lies from there (out). A raised one is a cord with radii that flows into the limb over blend mm. rise says by how
    much it stands out at each place: less than 0 at both ends, where it begins and ends inside the limb. A furrow has
    half its width and its depth. joint(name) gives the place of a joint, and the skin lies less than reach mm from it.
    """
    for part in raised:
        out = np.array(part["out"], float) / np.linalg.norm(part["out"])
        radii, rise = (np.array(part[k], float) for k in ("radii", "rise"))
        line = _beside(part, joint)
        f.tube(f.trace(line, out, reach=reach) - out * (radii - rise)[:, None], radii, blend=part["blend"])
    for part in furrows:
        f.crease(f.trace(_beside(part, joint), part["out"], reach=reach), part["width"], np.array(part["depth"], float))


def _beside(part, joint):
    shaft = Shaft(*(joint(name) for name in part["bone"]))
    return np.array([shaft(share) for share in part["along"]])


def column(h, rows, blend=50, spacing=8.0):
    """The leg standing on its pad, from level sections: height, middle in x and y, half width, back, front, squareness.

    The rows rise from a little below the ground. Make the last one about half as wide as the leg. Then the column ends
    inside the leg and leaves no step. An eighth number turns the section outward, in degrees.

    A sweep would fold where its wide sections meet in the bend above the pad. So the distances are worked out here on a
    grid, level by level. spacing is the mm between its points. It also rounds the way from section to section: a finer
    grid follows the rows more closely and gives a slightly different foot. Its usual value and that of blend suit a
    foot 55 cm long.
    """
    rows = np.array([(*row, 0.0)[:8] for row in rows], float)
    reach = rows[:, 3:6].max() + 1.2 * blend
    low = np.array([*(rows[:, 1:3].min(0) - reach), rows[0, 0]])
    count = np.ceil(([*(rows[:, 1:3].max(0) + reach), rows[-1, 0]] - low) / spacing).astype(int) + 1
    x, y, z = (low[i] + spacing * np.arange(count[i]) for i in range(3))
    level = gaussian_filter1d(PchipInterpolator(rows[:, 0], rows[:, 1:])(z), 1.75, axis=0, mode="nearest")
    middle_x, middle_y, half, back, front, square, turn = level.T
    x, y = (x[:, None, None] - middle_x), (y[None, :, None] - middle_y)
    cos, sin = np.cos(np.deg2rad(turn)), np.sin(np.deg2rad(turn))
    ahead, aside = x * cos + y * sin, y * cos - x * sin
    long = np.where(ahead > 0, front, back)
    out = ((np.abs(ahead) / long) ** square + (np.abs(aside) / half) ** square) ** (1 / square)
    # Nothing blends with what lies deeper inside than this.
    d = np.maximum(np.hypot(ahead, aside) * (1 - 1 / np.maximum(out, 1e-3)), -np.minimum(half, 1.8 * blend))
    steep = np.sqrt(sum(g * g for g in np.gradient(d, spacing)))
    d = np.maximum(d / np.maximum(steep, 0.6), z - rows[-1, 0]).astype(np.float32)
    h.volume({"distance": d, "origin": low, "spacing": spacing}, spacing, blend=blend, side=0)


def behind(digit, back, z=0.0, out=0.0):
    """A place so many mm behind the tip of a digit, moved outward by out and up to z."""
    a = np.deg2rad(digit["turn"])
    ahead, across = np.array((np.cos(a), np.sin(a))), np.array((-np.sin(a), np.cos(a)))
    return np.array([*(np.array(digit["tip"], float) - back * ahead + out * across), z])


def _across(digit):
    a = np.deg2rad(digit["turn"])
    return (-np.sin(a), np.cos(a), 0)


def toe(h, digit, blend, size=1.0):
    """The flesh of a toe: free only just behind its hoof, then rising over the bones and sinking into the instep."""
    long, high, half, reach = digit["length"], digit["height"], digit["width"] / 2, digit["reach"] * size
    back = np.array([250, 190, 135, 85, 42, 12, -16.0]) * reach  # Distance behind the edge of the skin on the hoof.
    top = high + np.array([92, 98, 80, 56, 34, 17, 3.0]) * reach * digit["rise"]
    wide = half * np.array([0.50, 0.70, 0.82, 0.92, 0.98, 1.03, 0.97])
    level = 14 * size
    path = [behind(digit, long + b, level) for b in back]
    sections = np.column_stack([wide, top - level, np.full(7, 40.0 * size), [2.0, 2.0, 2.0, 2.1, 2.2, 2.4, 2.6]])
    h.sweep(path, sections, blend=blend, sideways=_across(digit))


def hoof(frame, digit, size=1.0):
    """One hoof: a wedge with a worn, round front edge. Returns its field and the two corners of a box round it.

    Its height at each distance behind the tip just covers the bone.
    """
    f = Field(grain=0.6 * size)
    h = frame.on(f)
    long, high, half, level = digit["length"], digit["height"], digit["width"] / 2, 6 * size
    ahead = np.array([1.30, 1.00, 0.76, 0.50, 0.27, 0.11, 0.05, 0.02, 0.0])  # Share of the length behind the tip.
    top = np.interp(long * ahead, *np.array(digit["tops"], float).T)
    wide = half * np.array([0.84, 0.92, 0.99, 1.0, 0.92, 0.74, 0.58, 0.45, 0.30])
    square = [3.2, 3.2, 3.3, 3.3, 3.2, 3.0, 2.8, 2.6, 2.4]
    path = [behind(digit, long * a, level) for a in ahead]
    sections = np.column_stack([wide, top - level, np.full(9, 16.0 * size), square])
    h.sweep(path, sections, blend=0, sideways=_across(digit))
    # Behind the edge of the skin the hoof leaves the ground inside the pad, so that only the pad shows from below.
    path = [behind(digit, long * a, -30 * size) for a in (1.5, 1.1, 0.93)]
    hollow = [(half + 12 * size, up * size, 20 * size, 6) for up in (50, 37, 20)]
    h.sweep(path, hollow, blend=2 * size, sideways=_across(digit), cut=True)
    f.floor(0.5 * size, blend=13 * size)
    corners = frame(
        [
            behind(digit, long * a, z, out)
            for a in (-0.1, 1.45)
            for z in (-5 * size, high + 12 * size)
            for out in (-half - 8 * size, half + 8 * size)
        ]
    )
    return f, corners.min(0), corners.max(0)


def skin_edge(digit):
    """The line in which the skin ends on a hoof, from one side over the top to the other. It needs small triangles."""
    at = np.linspace(-1, 1, 15)
    ends = np.abs(at) > 0.99
    back = digit["length"] * np.where(ends, 0.45, 0.95)
    out, high = at * 0.52 * digit["width"], np.where(ends, 0.3, 0.8) * digit["height"]
    return np.array([behind(digit, *place) for place in zip(back, high, out)])


def slack(h, rng, side, center, radii, height, size=1.0):
    """A pad bulges under its load, a little more on one foot than on the other."""
    center = np.array(center, float) + rng.normal(0, 5 * size, 3) * (1, 1, 0.5)
    h.bump(center, radii, height * rng.uniform(0.75, 1.2), side=side)


def ankle(h, rows, folds, seed):
    """The skin over ankle or wrist lies in short folds that meet nowhere in a ring, on each side in its own way.

    rows are those of the column. Each of the folds has the two heights between which it lies (from and to) and what
    rings() needs: spacing, middle, span, width, depth and sag. As for folding.fold(), h has to find the skin as it was
    before the first fold.
    """
    for side in (1, -1):
        rng = np.random.default_rng(seed + side)
        for part in folds:
            more = {name: part[name] for name in ("spacing", "middle", "span", "width", "depth", "sag")}
            path = _middle(rows, part["from"], part["to"])
            rings(h, rng, path, pieces=(2,), apart=(0.5, 0.95), wave=0.22, sharp=0.35, side=side, **more)


def _middle(rows, low, high):
    """The center line of a column between two heights."""
    rows = np.array([row[:3] for row in rows], float)
    z = np.linspace(low, high, 6)
    return np.column_stack([np.interp(z, rows[:, 0], rows[:, 1]), np.interp(z, rows[:, 0], rows[:, 2]), z])
