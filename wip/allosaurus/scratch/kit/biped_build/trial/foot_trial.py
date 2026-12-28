"""A sculpted foot with three padded toes on the legs of the stick model: its weights come from the kit, and the walk
rolls over its real skin."""
import sys, time
import mujoco
import numpy as np
import stick
from sculptkit import biped, joints, mesh, parts, rig, studio
from sculptkit.claws import Claw
from sculptkit.field import Field
from table import WALK

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
at, ends = stick._leg()
say = lambda *a: print(*a, flush=True)
TOES = tuple(stick.TOES)
ANKLE, ROOT, KNEE = at["foot"], at["toe_3"], at["shin"]


def sculpt():
    f, mm = Field(), 1000.0
    ankle, root, knee = ANKLE * mm, ROOT * mm, KNEE * mm
    f.tube([ankle + 0.4 * (knee - ankle), ankle, 0.5 * (ankle + root), root + (-14, 0, 22)], [62, 60, 50, 52], blend=30,
           flat=np.array([50, 48, 52, 74]), flat_axis=(0, 1, 0))
    f.ellipsoid(root + (-22, 0, -12), (72, 92, 42), blend=26)
    horns = []
    for toe in TOES:
        a, b, c = at[f"toe_{toe}"] * mm, at[f"tip_{toe}"] * mm, ends[toe] * mm
        way = joints.unit((c - a) * (1, 1, 0))
        yaw, across = np.degrees(np.arctan2(way[1], way[0])), np.array((-way[1], way[0], 0))
        f.tube([a, b, c], [42, 34, 23], blend=14, flat=np.array([44, 38, 28]), flat_axis=across)
        # Pads, wider than the bones above them. The sole flattens them.
        for place, long, wide in ((0.45 * a + 0.55 * b, 46, 43), (0.8 * b + 0.2 * c, 42, 40), (0.2 * b + 0.8 * c, 46, 34)):
            f.ellipsoid((*place[:2], 17), (long, wide, 21), blend=8, yaw=yaw)
        horns.append(Claw(c + (0, 0, 6), c + 60 * way - (0, 0, 14), (0, 0, 1), length=88, arc=48, height=34, width=34, blunt=0.1, keel=0.12))
    f.floor(0, 6)
    low, high = (ankle[0] - 110, -25, -9), (max(c[0] for c in ends.values()) * mm + 45, 345, ankle[2] + 150)
    v, g = mesh.carve(f, [(low, high, 6.0)], lambda p: np.full(len(p), 9.0), lambda p: np.full(len(p), 0.5), 3.0)
    return v / mm, g, [(h.mesh(16, 14)[0] / mm, h.mesh(16, 14)[1]) for h in horns]


def weights(p, bones):
    """What the rigger of a foot with several toes does with the kit: which toe, and how far along it."""
    table, names = np.zeros((len(p), len(bones))), list(bones)
    foot = joints.past(p, KNEE, ANKLE, ROOT, 0.05, 0.05)
    limbs = [([at[f"toe_{t}"], at[f"tip_{t}"], ends[t]], (0.042, 0.034)) for t in TOES]
    for toe, near in zip(TOES, joints.among(p, limbs, 0.008)):
        a, b, c = at[f"toe_{toe}"], at[f"tip_{toe}"], ends[toe]
        ways = joints.unit(joints.unit(ROOT - ANKLE) + joints.unit(b - a)), joints.unit(joints.unit(b - a) + joints.unit(c - b))
        shares = joints.chain(p, (a, b), ways, (0.045, 0.035))
        for bone, share in zip(("foot", f"toe_{toe}", f"tip_{toe}"), shares.T):
            table[:, names.index(f"left_{bone}")] += foot * near * share
    table[:, names.index("left_shin")] = 1 - foot
    return table


def main():
    start = time.time()
    v, g, horns = sculpt()
    say(f"foot of {len(g):,} triangles in {time.time() - start:.0f} s, lowest place {1000 * v[:, 2].min():.2f} mm")
    bones = stick.bones()
    table = weights(v, bones)
    say(f"weights add up to 1 within {np.abs(table.sum(1) - 1).max():.1e}")
    stiff = [np.eye(len(bones))[np.full(len(h), list(bones).index(f"left_tip_{t}"))] for t, (h, _) in zip(TOES, horns)]
    allv, allw = np.vstack([v, *(h for h, _ in horns)]), np.vstack([table, *stiff])
    rig.write_model(f"{OUT}/stick.xml", "stick", "A stick model for a trial.", bones)
    model = rig.load(f"{OUT}/stick.xml")
    skin = biped.underfoot(allv, allw, bones, stick.LEG)
    say({k: (len(x), f"lowest {1000 * x[:, 2].min():.1f}") for k, x in skin.items()})
    start = time.time()
    walk = biped.Walk(model, bones, stick.NAMES, WALK, skin, 0.03)
    poses = walk(say=say)
    say(f"{len(poses)} frames in {time.time() - start:.1f} s")
    data, down = mujoco.MjData(model), walk.courses["left_hind"][3]
    ids = [model.body(n).id for n in bones]
    rest = np.array([b.at for b in bones.values()])
    def laid(q):
        data.qpos[:] = q
        mujoco.mj_kinematics(model, data)
        turned = np.stack([data.xpos[i] + (allv - r) @ data.xmat[i].reshape(3, 3).T for i, r in zip(ids, rest)])
        return np.einsum("vb,bvk->vk", allw, turned)
    every = np.stack([laid(q) for q in poses])
    low = 1000 * every[:, :, 2].min(1)
    say(f"lowest skin while down {low[down].min():.1f} to {low[down].max():.1f} mm, in the air {low[~down].min():.1f} to {low[~down].max():.1f} mm")
    touch = (every[1:, :, 2] < 2e-3) & (every[:-1, :, 2] < 2e-3) & (down[1:] & down[:-1])[:, None]
    moved = 1000 * np.linalg.norm(np.diff(every, axis=0)[..., :2], axis=2)
    per = np.array([m[t].mean() if t.any() else 0 for m, t in zip(moved, touch)])
    say(f"skin on the ground moves {per[down[1:]].mean():.2f} mm in a frame on average, most {per.max():.1f}")
    for part, own in (("skin", np.arange(len(allv)) < len(v)), ("horn", np.arange(len(allv)) >= len(v))):
        z = 1000 * every[:, own, 2].min(1)
        say(f"   {part}: lowest while down {z[down].min():.1f} mm")
    # The left foot at eight moments, each beside its print, from the side.
    first = np.flatnonzero(down & ~np.roll(down, 1))[1] if not down[0] else 0
    stands = int(np.argmin(down[first:])) if not down[first:].all() else len(down) - first
    show, tris = {}, [g]
    n = len(v)
    for h, hg in horns:
        tris.append(hg + n); n += len(h)
    picked = [first - 3] + [first + int(round(s * stands)) for s in (0.02, 0.12, 0.45, 0.70, 0.85, 0.97)] + [first + stands + 3]
    print_at = every[first + stands // 3][:len(v)].mean(0)
    for k, i in enumerate(picked):
        p = every[i % len(poses)] - (print_at[0], print_at[1], 0)
        if i in (picked[0], picked[-1]):  # In the air the foot is elsewhere.
            p = p - (p[:len(v), 0].mean(), 0, 0)
        shift = (700 * (k % 4), 0, -900 * (k // 4))
        show[f"skin_{k}"] = (1000 * p[:len(v)] + shift, g, (0.42, 0.37, 0.31))
        show[f"horn_{k}"] = (1000 * p[len(v):] + shift, np.vstack(tris[1:]) - len(v), (0.10, 0.085, 0.07))
    for row in range(2):
        box = np.array([(x, y, z) for x in (-420, 2520) for y in (-260, 260) for z in (-14, -0.2)], float) - (0, 0, 900 * row)
        quads = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        show[f"ground_{row}"] = (box, np.vstack([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]]), (0.55, 0.50, 0.42))
    views = [((1050, 0, -300), 5200, -90, 4, 60)]
    studio.clay(f"{OUT}/roll.png", show, views, size=(1900, 1150), samples=20, columns=1)
    close = {k: x for k, x in show.items() if k in ("skin_2", "horn_2", "skin_5", "horn_5", "ground_0", "ground_1")}
    views = [((1400, 0, 80), 1500, -60, 24, 60), ((700, 0, -820), 1500, -60, 24, 60), ((700, 0, -820), 1500, 150, 24, 60), ((1400, 0, 80), 1500, 150, 24, 60)]
    studio.clay(f"{OUT}/close.png", close, views, size=(900, 600), samples=20, columns=2)
    say("frames", picked, "of", len(poses), "down for", stands)

if __name__ == '__main__':
    main()
