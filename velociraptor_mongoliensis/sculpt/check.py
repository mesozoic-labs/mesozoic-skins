"""Measure the finished meshes and print them beside the evidence.

python check.py OUT        after "python make.py form OUT"

Targets come from the "check" part of adult.json and from the measured bones. A star marks what lies outside the range given there,
or more than 5 percent and 3 mm away where the source gives no range.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import animal  # noqa: E402
import arms  # noqa: E402
import bones  # noqa: E402
import claws  # noqa: E402
import legs  # noqa: E402
import skeleton  # noqa: E402
from adult import FINGERS, FOOT, FOREARM, HAND, HEAD, JOINTS, SHANK, SPEC, SPINE, THIGH, TOES, UPPER_ARM, number  # noqa: E402
from sculptkit.field import Field  # noqa: E402
from sculptkit.rig import owners  # noqa: E402


def slice_(v, f, origin, normal):
    """Where a mesh crosses a plane: the ends of every piece of the outline, (n, 2, 3)."""
    side = (v - origin) @ np.asarray(normal, float)
    side = np.where(np.abs(side) < 1e-6, 1e-6, side)
    t = f[np.abs(np.sign(side[f]).sum(1)) < 3]
    ends = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        i, j = t[:, a], t[:, b]
        cut = side[i] * side[j] < 0
        w = side[i] / np.where(cut, side[i] - side[j], 1)
        ends.append(np.where(cut[:, None], v[i] + w[:, None] * (v[j] - v[i]), np.nan))
    ends = np.stack(ends, 1)
    good = np.isfinite(ends[..., 0]).sum(1) == 2
    return ends[good][np.isfinite(ends[good][..., 0])].reshape(-1, 2, 3)


def across(pieces, at, along):
    """The outline's reach along a direction through a place: the nearest crossing on either side of it."""
    along = np.asarray(along, float) / np.linalg.norm(along)
    p = pieces - at
    s = p @ along
    aside = p - s[..., None] * along
    # The other axis inside the plane: whatever is left once the direction is taken out.
    _, _, axes = np.linalg.svd(aside.reshape(-1, 3), full_matrices=False)
    o = aside @ axes[0]
    cut = o[:, 0] * o[:, 1] <= 0
    w = o[cut, 0] / np.where(o[cut, 0] == o[cut, 1], 1, o[cut, 0] - o[cut, 1])
    hit = s[cut, 0] + w * (s[cut, 1] - s[cut, 0])
    return (hit[hit > 0].min() if (hit > 0).any() else np.nan) - (hit[hit < 0].max() if (hit < 0).any() else np.nan)


def leave(field, at, way, step=0.5):
    """How far a field's inside reaches from a place, along a direction and against it."""
    out = np.arange(0, 100, step)[:, None] * np.asarray(way, float)
    return [step * float(np.argmax(np.append(field(at + s * out) > 0, True))) for s in (1, -1)]


def weigh(field, low=animal.LOW, high=animal.HIGH, spacing=6.0):
    """The flesh as small cubes: the body part, the place in millimetres and the mass of each, with the densities in adult.json."""
    axes = [np.arange(a + spacing / 2, b, spacing) for a, b in zip(low, high)]
    q = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
    q = q[field(q) < 0]
    table = skeleton.bodies()
    names = np.array(list(table))
    owner = names[owners(q / 1000, table)[0]]
    dense = SPEC["flesh"]["densities"]["value"]
    kind = {"skull": "head", "pelvis": "trunk", "chest": "trunk"}
    kind = [kind.get(n, n.split("_")[0] if n.startswith(("neck", "tail")) else "limbs") for n in owner]
    mass = np.array([dense[k] for k in kind]) * (spacing / 1000) ** 3
    return owner, q, mass


def rows(form):
    """Every comparison as (what, value, target, low, high)."""
    v, f = form["flesh_v"], form["flesh_f"]
    check = SPEC["check"]
    out = [(name, value, target, None, None) for name, value, target in skeleton.lengths()]
    ours = {**JOINTS, "toe_base_3": TOES[3][0], "toe_tip_3": TOES[3][-1], "toe_tip_2": TOES[2][-1], "finger_2_tip": HAND(FINGERS[2][-1]),
            "head_joint": JOINTS["head"], "jaw_joint": HEAD([0, 32, 0]), "snout_tip": JOINTS["snout"]}  # fmt: skip
    away = {k: np.linalg.norm(ours[k] - np.array(p)) for k, p in check["joints"]["value"].items()}
    worst = max(away, key=away.get)
    out.append((f"joints, most out of place: {worst.replace('_', ' ')}", away[worst], 0.0, 0, 3))

    def add(what, value, name=None, target=None):
        entry = check.get(name, {})
        low, high = entry.get("range", (None, None))
        out.append((what, value, entry.get("value", target), low, high))

    add("straight along the ground, snout to tail tip", np.ptp(v[:, 0]), "straight_length")
    top = v[v[:, 0] > 430]
    add("top of the head", top[:, 2].max(), "head_top")
    middle = np.array([250.0, 0, 432])
    cut = slice_(v, f, middle, (1, 0, 0))
    add("back at the shoulders", cut[np.abs(cut[..., 1]) < 12][:, 2].max(), "back_at_shoulders")
    skull = HEAD.local(v[v[:, 0] > 470])
    add("width of the head's skin", 2 * skull[:, 1].max(), "skull_width")
    horn = {n: (cv, cf) for n, cv, cf, _ in claws.extras()}
    left = v[(v[:, 1] > 10) & (v[:, 2] < 40)]
    add(
        "foot, heel pad to tip of horn III",
        horn["l_toe_3"][0][:, 0].max() - left[left[:, 1] < 70][:, 0].min(),
        "foot_length",
    )
    toes = slice_(v, f, TOES[4][3] - (6, 0, 0), (1, 0, 0))
    toes = toes[(toes[..., 1] > 20).all(1) & (toes[..., 2] < 24).all(1)]
    add("across toes III and IV", np.ptp(toes[..., 1]), "toes_3_4_width")
    sickle = claws.claw("sickle")
    add(
        "sickle claw, horn along the outer curve",
        np.linalg.norm(np.diff(sickle.ridge(np.linspace(0, 1, 60))[0], axis=0), axis=1).sum(),
        "sickle_claw_curve",
    )
    return out


def stations(form):
    """Skin against the recommended outline: root mean square and largest difference for each set of sections."""
    v, f = form["flesh_v"], form["flesh_f"]
    out = []
    table = number("check", "body")
    gaps = {"top": [], "bottom": [], "half width": []}
    for x, top, low, half in table[table[:, 0] < 440]:
        cut = slice_(v, f, np.array([x, 0, 0]), (1, 0, 0))
        mid = cut[np.abs(cut[..., 1]).max(1) < 9]
        if len(mid):
            gaps["top"].append((x, mid[..., 2].max() - top)), gaps["bottom"].append((x, mid[..., 2].min() - low))
        level = 0.5 * (top + low) + 0.12 * (top - low)
        if x > 120 or x < -175:  # The thighs cover the sides between these.
            near = cut[np.abs(cut[..., 2] - level).min(1) < 4]
            if len(near):
                gaps["half width"].append((x, np.abs(near[..., 1]).max() - half))
    out += [(f"body, {k}", np.array(g)) for k, g in gaps.items()]
    gaps = {"top": [], "bottom": [], "half width": []}
    for x, top, low, half in number("check", "head"):
        if x < 15:
            continue  # The neck begins here.
        cut = HEAD.local(slice_(v, f, HEAD([x, 0, 0]), HEAD.axes[0]))
        mid = cut[np.abs(cut[..., 1]).max(1) < 6]
        gaps["top"].append((x, mid[..., 2].max() - top)), gaps["bottom"].append((x, mid[..., 2].min() - low))
        gaps["half width"].append((x, cut[..., 1].max() - half))
    out += [(f"head, {k}", np.array(g)) for k, g in gaps.items()]
    alone = Field(grain=1.0)
    legs.thigh(alone)
    arms.arm(alone)
    for name, part in (
        ("thigh", THIGH),
        ("shank", SHANK),
        ("metatarsus", FOOT),
        ("upper_arm", UPPER_ARM),
        ("forearm", FOREARM),
    ):
        depth, width = [], []
        for t, deep, wide in number("check", name):
            if t > 0.97 or (name == "metatarsus" and t > 0.8):
                continue  # The next part begins here.
            if name == "thigh" and t < 0.1:
                continue  # The hip joint lies inside the trunk.
            at = part(t)
            if name == "metatarsus" and t > 0.4:
                wide = np.nan  # The first toe adds to the width from here on.
            if name in ("thigh", "upper_arm"):  # These lie in the side of the body, so they are measured without it.
                for table, way, want in ((depth, part.front, deep), (width, part.out, wide)):
                    table.append((t, sum(leave(alone, at, way)) - want))
                continue
            cut = slice_(v, f, at, part.axis)
            cut = cut[np.linalg.norm(cut - at, axis=-1).max(1) < 60]
            depth.append((t, across(cut, at, part.front) - deep)), width.append((t, across(cut, at, part.out) - wide))
        out += [
            (f"{name.replace('_', ' ')}, depth", np.array(depth)),
            (f"{name.replace('_', ' ')}, width", np.array(width)),
        ]
    return out


def fit(field, meshes):
    """How deep the bones lie under the skin: for each set the share outside, and the thinnest and usual cover in millimetres."""
    for name, v, _ in meshes:
        d = -field(v[:: max(len(v) // 40000, 1)])
        yield name, float(np.mean(d < 0)), *(float(q) for q in np.percentile(d, [0.1, 5, 50]))


def report(form, say=print):
    say(f"{'':44s}{'model':>9s}{'target':>9s}{'gap':>8s}   range")
    for what, value, target, low, high in rows(form):
        gap = value - target
        off = not (low <= value <= high) if low is not None else abs(gap) > max(3.0, 0.05 * abs(target))
        say(
            f"{what:44s}{value:9.1f}{target:9.1f}{gap:+8.1f}{' *' if off else '  '} {f'{low:g} to {high:g}' if low is not None else ''}"
        )
    field = animal.form()
    owner, places, mass = weigh(field)
    check = SPEC["check"]
    middle = (mass[:, None] * places).sum(0) / mass.sum()
    for what, value, name in (
        ("volume of the flesh, liters", form["flesh_liters"], "volume"),
        ("mass of the flesh, kg", mass.sum(), "mass"),
        ("center of mass ahead of the hips", middle[0], "center_of_mass_x"),
    ):
        low, high = check[name]["range"]
        off = " " if low <= value <= high else "*"
        say(
            f"{what:44s}{value:9.1f}{check[name]['value']:9.1f}{value - check[name]['value']:+8.1f} {off} {low:g} to {high:g}"
        )
    say(f"{'center of mass above the ground':44s}{middle[2]:9.1f}")
    groups = {
        "head": ("skull",), "neck": ("neck",), "trunk": ("pelvis", "chest"), "tail": ("tail",),
        "legs": ("_thigh", "_tibia", "_metatarsus", "_toe", "_tip"), "arms": ("_arm", "_forearm", "_hand", "_thumb", "_fingers"),
    }  # fmt: skip
    shares = {
        k: sum(mass[owner == n].sum() for n in np.unique(owner) if any(p in n for p in parts))
        for k, parts in groups.items()
    }
    say("share of the mass, percent: " + ", ".join(f"{k} {100 * s / mass.sum():.1f}" for k, s in shares.items()))
    say(f"\n{'sections: skin minus evidence, mm':44s}{'usual':>9s}{'largest':>9s}   where")
    for what, gaps in stations(form):
        gaps = gaps[np.isfinite(gaps[:, 1])]
        i = np.argmax(np.abs(gaps[:, 1]))
        say(f"{what:44s}{np.sqrt(np.mean(gaps[:, 1] ** 2)):9.1f}{gaps[i, 1]:+9.1f}   at {gaps[i, 0]:g}")
    say(f"\n{'bones under the skin':32s}{'outside':>9s}{'thinnest':>10s}{'5 %':>7s}{'half':>7s}")
    for name, outside, least, thin, half in fit(field, bones.meshes()):
        say(f"{name:32s}{100 * outside:8.2f}%{least:10.1f}{thin:7.1f}{half:7.1f}")
    quills, plumage = form["quills_v"], form["plumage_v"]
    say(f"\nfeathers: lowest wing tip {quills[quills[:, 0] > -200][:, 2].min():.0f} above the ground, "
        f"widest {2 * np.abs(plumage[:, 1]).max():.0f}, tail feathers end {SPINE(SPINE.tail_tip)[0] - quills[:, 0].min():.0f} behind the last vertebra, "
        f"whole animal {max(form['hide_v'][:, 0].max(), plumage[:, 0].max()) - quills[:, 0].min():.0f} long")  # fmt: skip
    say(f"third toe's pads touch the ground: {form['hide_v'][:, 2].min():.1f}, toe tips {TOES[3][-1][2]:.1f}")


if __name__ == "__main__":
    report(np.load(Path(sys.argv[1]) / "form.npz"))
