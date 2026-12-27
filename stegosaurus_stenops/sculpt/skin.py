"""Give the finished meshes their UV maps and images: the hide in two parts, the plates, other horn, hooves, eyes and mouth.

Everything is worked out from the form and the fields behind it, so this can run again after every change of the form.
"""

from types import SimpleNamespace

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, median_filter
from scipy.spatial import cKDTree

import accents
import animal
import blades
import bosses
import charts
import colors
import hide
import keratin
import lining
import regions
from sculptkit import atlas, fibers, layout, scales, surface

#: Pixels along each side of the images. near holds head, neck and the legs below knee and elbow.
SIZE = {"body": 4096, "near": 4096, "plates": 4096, "horn": 2048, "hooves": 1024, "eyes": 1024, "mouth": 512}
#: The relief is stored in steps of this many mm, and one step is one of the 65,535 grays of the image.
STEP = 0.02
#: How much of the relief's own shading goes into the image for MuJoCo. The hide needs less: with more, the seams between
#: its scales join into a dark net that is stronger than the folds.
SHADED, SHADED_HIDE = 0.80, 0.42
#: Folds have scales in rows beside them if they are deeper than the first number and half their width is no more than
#: the second, both in mm.
FOLDS = 0.8, 20.0


def _bottoms(field, lines, v, normal):
    """The bottom of each fold on the finished skin. The kit gives the line on which it was drawn, on the skin as it was
    before. A deep fold lies up to 25 mm under its line. Where other flesh covers a line, as between two spikes, it ends.
    """
    near, out, down = cKDTree(v), [], np.arange(-6.0, 45.0)
    for line in lines:
        way = normal[near.query(line, k=80)[1]].sum(1)
        way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        flesh = field((line[:, None] - down[:, None] * way[:, None]).reshape(-1, 3)).reshape(len(line), -1) < 0
        deep = np.where(flesh.any(1), down[flesh.argmax(1)], 0.0).clip(0)
        low, free = line - gaussian_filter1d(median_filter(deep, 5), 1.0)[:, None] * way, ~flesh[:, 0]
        runs = np.split(np.arange(len(line)), np.flatnonzero(np.diff(free)) + 1)
        out += [low[run] for run in runs if free[run[0]] and len(run) > 3]
    return out


def facts(form, say=print):
    """What only the field knows: where the folds of the skin have their bottoms, and how open each vertex lies to the
    light."""
    field = animal.hide()
    say("the field")
    v, normal = form["hide_v"], surface.normals(form["hide_v"], form["hide_f"])
    lines = _bottoms(field, layout.folds(field, *FOLDS), v, normal)
    seen = surface.shelter(field, v, normal)
    say(f"{len(lines)} folds, and how much light reaches into them")
    return lines, seen


def prepare(form, lines, seen, say=print):
    """The hide with its scales, and all that its painter needs."""
    v, f, jaw = form["hide_v"], form["hide_f"], form["hide_jaw"]
    v, f, seen, jaw = surface.keep(v, f, charts.visible(v, f, jaw), seen, jaw)
    normal = surface.normals(v, f)
    say(f"{len(f):,} of {len(form['hide_f']):,} triangles can be seen")
    graph, smooth = surface.neighbors(f, len(v)), normal
    for _ in range(12):  # What lies where on the animal does not depend on single wrinkles.
        smooth = graph @ smooth
    smooth /= np.linalg.norm(smooth, axis=1, keepdims=True)
    places = regions.Places(v, smooth)
    share = regions.shares(places)
    skin = regions.values(share, places)
    say("the kinds of skin")
    mosaic = bosses.turned(bosses.lay(scales.Ground(v, f, smooth), skin, share, lines, say))
    say(f"{len(mosaic.kind):,} scales")
    color = colors.pattern(
        regions.Places(mosaic.center, mosaic.normal), share[mosaic.vertex], mosaic.chance, mosaic.kind
    )
    return SimpleNamespace(
        v=v, f=f, n=normal, places=places, share=share, open=seen, size=skin.size, jaw=jaw,
        painter=hide.Hide(mosaic, skin, color),
    )  # fmt: skip


def cut(made, say=print):
    """The two parts of the hide: {name: (triangles, UVs)}."""
    close, out = charts.close_by(made.v[made.f].mean(1)), {}
    for name, own, cutter in (("body", ~close, charts.body), ("near", close, charts.near)):
        f = made.f[own]
        uv, piece = charts.lay_out(made.v, f, *cutter(made.v, f, made.places, made.share), name)
        out[name] = f, uv
        say(f"{name}: {len(np.unique(piece))} kinds of pieces fill {atlas.covered(uv):.0%} of the image")
    return out


def carried(made):
    """What the painter of the hide wants to know at each vertex."""
    return {"size": made.size} | hide.creased(made.share) | accents.places(made.places, made.v)


def paint_hide(made, part, carry, size):
    f, uv = part
    carry = carry | {"pixel": atlas.pixels_at(made.v, f, uv, size)}
    return atlas.bake(made.v, f, uv, size, made.painter, made.n, carry=carry, openness=made.open, depth=SHADED_HIDE)


def paint_piece(form, name, size):
    """The plates, beak and spikes, the hooves, or the lining of the mouth."""
    v, f = form[f"{name}_v"], form[f"{name}_f"]
    if name == "plates":
        where, painter = {"number": form["plates_number"]}, blades.Plates()
        label, fine = blades.charts(v, f, form["plates_number"])
    elif name == "horn":
        where, painter = keratin.horn_places(v, form["horn_number"]), keratin.horn_painter()
        label, fine = keratin.horn_charts(v, f, where)
    elif name == "hooves":
        where, painter = keratin.hoof_places(v, f), keratin.Hooves()
        label, fine = fibers.hoof_charts(v, f, where)
    else:
        where, painter = lining.places(v, f), lining.Lining()
        label, fine = lining.charts(v, f, where)
    label = atlas.tidy(f, label, len(v), smallest=40, share=0.1)
    uv = atlas.unwrap(v / 1000, f, atlas.straighten(f, label, len(v), rounds=6), density=fine, margin=0.003, least=0.3)
    where = where | {"pixel": atlas.pixels_at(v, f, uv, size)}
    images = atlas.bake(v, f, uv, size, painter, surface.normals(v, f), carry=where, depth=SHADED)
    if "hollow" in images:
        images["lit"] *= images.pop("hollow")[..., None]
    return uv, images


def paint(form, out, share=1.0, only=None, say=print):
    """All images, written into the folder out, and the arrays that place them on the meshes."""
    sizes = {name: int(size * share) for name, size in SIZE.items()}
    wanted, result, folder = only or list(SIZE), {}, out / "textures"
    if {"body", "near"} & set(wanted):
        made = prepare(form, *facts(form, say), say)
        parts, carry = cut(made, say), carried(made)
        result |= {"hide_v": made.v, "hide_n": made.n, "hide_jaw": made.jaw}
        for name in ("body", "near"):
            if name in wanted:
                images = paint_hide(made, parts[name], carry, sizes[name])
                result |= {f"{name}_f": parts[name][0], f"{name}_uv": parts[name][1]}
                result[f"{name}_depth"] = atlas.save_small(folder, name, images, STEP)
                say(f"{name} painted")
    for name in ("plates", "horn", "hooves", "mouth"):
        if name in wanted:
            uv, images = paint_piece(form, name, sizes[name])
            if "thin" in images:  # Where the edge of a plate lets light through. It changes slowly.
                thin = Image.fromarray(atlas.as_bytes(images.pop("thin")))
                folder.mkdir(parents=True, exist_ok=True)
                thin.resize((sizes[name] // 4,) * 2, Image.BOX).save(folder / f"{name}_thin.jpg", quality=90)
            result |= {f"{name}_uv": uv, f"{name}_depth": atlas.save_small(folder, name, images, STEP)}
            say(f"{name} painted: {atlas.covered(uv):.0%} of the image")
    if "eyes" in wanted:
        folder.mkdir(parents=True, exist_ok=True)
        for look in ("color", "mujoco"):
            colors.eye_image(sizes["eyes"], look).save(folder / f"eyes_{look}.png")
        result["eyes_uv"] = np.tile(animal.eyes()[1], (2, 1))
        say("eyes painted")
    return result
