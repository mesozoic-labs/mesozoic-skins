"""Give the finished meshes their UV maps and images: the hide in two parts, horn, hooves, eyes and lining of the mouth.

Everything is worked out from the form and the fields behind it, so this can run again after every change of the form.
"""

from types import SimpleNamespace

import numpy as np

import accents
import animal
import charts
import colors
import cones
import hide
import keratin
import lining
import regions
import rows
from sculptkit import atlas, fibers, layout, scales, surface

#: Pixels along each side of the images.
SIZE = {"body": 4096, "head": 4096, "horn": 2048, "claws": 1024, "eyes": 1024, "mouth": 512}
#: The relief is stored in steps of this many mm, and one step is one of the 65,535 grays of the image. Finer steps, or
#: grays that are farther apart, would only make the files larger.
STEP = 0.02
#: How much of the relief's own shading goes into the image for MuJoCo. The hide needs less: with more, the seams between
#: its scales join into a dark net that is stronger than the folds.
SHADED, SHADED_HIDE = 0.80, 0.46
#: Folds have scales in rows beside them if they are deeper than the first number and half their width is no more than
#: the second, both in mm.
FOLDS = 1.8, 36.0


def facts(form, say=print):
    """What only the field knows: where folds were pressed into the skin, and how open each vertex lies to the light."""
    field = animal.hide()
    say("the field")
    v, f = form["hide_v"], form["hide_f"]
    lines = layout.folds(field, *FOLDS)
    seen = surface.shelter(field, v, surface.normals(v, f))
    say(f"{len(lines)} folds, and how much light reaches into them")
    return lines, seen


def prepare(form, lines, seen, say=print):
    """The hide with its cones, and all that its painter needs."""
    v, f, jaw = form["hide_v"], form["hide_f"], form["hide_jaw"]
    v, f, seen, jaw = surface.keep(v, f, charts.visible(v, f, jaw), seen, jaw)
    normal = surface.normals(v, f)
    say(f"{len(f):,} of {len(form['hide_f']):,} triangles can be seen")
    graph, smooth = surface.neighbors(f, len(v)), normal
    for _ in range(12):  # What lies where on the animal does not depend on single wrinkles.
        smooth = graph @ smooth
    smooth /= np.linalg.norm(smooth, axis=1, keepdims=True)
    share = regions.shares(regions.Places(v, smooth))
    for _ in range(10):
        share = graph @ share
    share = share.astype(np.float32)
    skin = regions.values(share, regions.Places(v, smooth))
    say("the kinds of skin")
    ground = scales.Ground(v, f, smooth)
    mosaic = rows.lay(ground, skin, lines, say)
    say(f"{len(mosaic.kind):,} scales")
    q = regions.Places(mosaic.center, mosaic.normal)
    color = colors.pattern(q, share[mosaic.vertex], regions.NAMES, mosaic.chance, mosaic.kind, mosaic.center)
    cone = cones.Cones(ground, mosaic)
    v, f, raised, parents = cones.press(v, f, normal, cone)
    say(f"{len(cone.rows)} cones, {len(f):,} triangles")

    def bring(values):
        return (values[parents[:, 0]] + values[parents[:, 1]]) / 2

    return SimpleNamespace(
        v=v, f=f, n=surface.normals(v, f), smooth=bring(smooth), share=bring(share), open=bring(seen), raised=raised,
        size=bring(skin.size), jaw=bring(jaw), painter=hide.Hide(mosaic, skin, color, cone), mosaic=mosaic,
    )  # fmt: skip


def cut(made, say=print):
    """The two parts of the hide: {name: (triangles, UVs, the piece each triangle lies in)}."""
    q = regions.Places(made.v, made.smooth)
    front = charts.of_head(made.v[made.f].mean(1))
    out = {}
    for name, own, cutter in (("body", ~front, charts.body), ("head", front, charts.head)):
        f = made.f[own]
        kind, piece = cutter(made.v, f, q, made.share)
        uv, piece = charts.lay_out(made.v, f, kind, piece, name)
        out[name] = f, uv, piece
        say(f"{name}: {len(np.unique(piece))} kinds of pieces fill {atlas.covered(uv):.0%} of the image")
    return out


def carried(made):
    """What the painter of the hide wants to know at each vertex."""
    out = {"size": made.size, "raised": made.raised, "open": made.open}
    q = regions.Places(made.v, made.smooth)
    out |= hide.creased(made.share, regions.NAMES)
    out["tone"] = colors.ground(q, made.share, regions.NAMES, made.v)
    out |= accents.places(q, made.v)
    made.painter.cap = out["cap"][made.mosaic.vertex]
    return out


def paint_hide(made, part, carry, size):
    f, uv, _ = part
    carry = carry | {"pixel": atlas.pixels_at(made.v, f, uv, size)}
    return atlas.bake(made.v, f, uv, size, made.painter, made.n, carry=carry, openness=made.open, depth=SHADED_HIDE)


def paint_piece(form, name, size):
    """The horns and the beak, the hooves, or the lining of the mouth."""
    v, f = form[f"{name}_v"], form[f"{name}_f"]
    places, cutter, painter, margin = {
        "horn": (keratin.horn_places, keratin.horn_charts, keratin.horn_painter(), 0.004),
        "claws": (keratin.hoof_places, fibers.hoof_charts, keratin.hoof_painter(), 0.006),
        "mouth": (lining.places, lining.charts, lining.Lining(), 0.006),
    }[name]
    where = places(v, f)
    label, fine = cutter(v, f, where)
    label = atlas.tidy(f, label, len(v), smallest=40, share=0.1)
    uv = atlas.unwrap(v / 1000, f, atlas.straighten(f, label, len(v), rounds=6), density=fine, margin=margin, least=0.3)
    images = atlas.bake(v, f, uv, size, painter, surface.normals(v, f), carry=where, depth=SHADED)
    if "hollow" in images:
        images["lit"] *= images.pop("hollow")[..., None]
    return uv, images


def paint(form, out, share=1.0, only=None, say=print):
    """All images, written into the folder out, and the arrays that place them on the meshes."""
    sizes = {name: int(size * share) for name, size in SIZE.items()}
    wanted = only or list(SIZE)
    made, result, folder = None, {}, out / "textures"
    if {"body", "head"} & set(wanted):
        made = prepare(form, *facts(form, say), say)
        parts, carry = cut(made, say), carried(made)
        result |= {"hide_v": made.v, "hide_n": made.n, "hide_jaw": made.jaw}
        for name in ("body", "head"):
            if name in wanted:
                images = paint_hide(made, parts[name], carry, sizes[name])
                result |= {f"{name}_f": parts[name][0], f"{name}_uv": parts[name][1]}
                result[f"{name}_depth"] = atlas.save_small(folder, name, images, STEP)
                say(f"{name} painted")
    for name in ("horn", "claws", "mouth"):
        if name in wanted:
            uv, images = paint_piece(form, name, sizes[name])
            result |= {f"{name}_uv": uv, f"{name}_depth": atlas.save_small(folder, name, images, STEP)}
            say(f"{name} painted")
    if "eyes" in wanted:
        folder.mkdir(parents=True, exist_ok=True)
        for look in ("color", "mujoco"):
            colors.eye_image(sizes["eyes"], look).save(folder / f"eyes_{look}.png")
        result["eyes_uv"] = np.tile(animal.eyes()[1], (2, 1))
        say("eyes painted")
    return result
