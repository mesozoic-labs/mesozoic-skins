"""Give the finished meshes their UV maps and images: the hide in two parts, crests, claws, teeth, mouth and eyes.

Everything is worked out from the form and the fields behind it, so this can run again after every change of the form.
"""

from types import SimpleNamespace

import numpy as np
from scipy.spatial import cKDTree

import animal
import charts
import colors
import face
import hide
import keratin
import lining
import mouth
import regions
import rows
import talons
import ways
from sculptkit import atlas, creases, layout, parts, scales, surface

#: Pixels along each side of the images. head holds head, neck, hands and feet.
SIZE = {"body": 4096, "head": 4096, "crests": 1024, "claws": 2048, "teeth": 1024, "mouth": 2048, "eyes": 1024}
HIDE = "body", "head"
#: The relief is stored in steps of this many mm, and one step is one of the 65,535 grays of the image.
STEP = 0.02
#: How much of the relief's own shading goes into the image for MuJoCo.
SHADED_HIDE, SHADED = 0.45, 0.70
#: Folds have scales in rows beside them if they are deeper than the first number and half their width is no more than
#: the second, both in mm.
FOLDS = 0.8, 20.0
#: The bottoms of the folds lie under the skin as it was before. They are looked for above this depth in mm.
DEEPEST = 45.0
#: The cells in which the lines of the wrinkles are kept, and how far scales go on beyond the edge of their part, in mm.
CELL, BEYOND = {"body": 12.0, "head": 7.0}, 14.0


def facts(form, say=print):
    """What only the field knows: where the folds of the skin have their bottoms, and how open each vertex lies to the
    light."""
    field = animal.hide()
    say("the field")
    v, normal = form["hide_v"].astype(float), surface.normals(form["hide_v"], form["hide_f"])
    lines = layout.bottoms(field, layout.folds(field, *FOLDS), v, normal, DEEPEST)
    seen = surface.shelter(field, v, normal)
    say(f"{len(lines)} folds, and how much light reaches into them")
    return lines, seen


def prepare(form, lines, seen, name, say=print):
    """One part of the hide with its scales, and all that its painter needs. What lies where is asked of the animal at
    rest, but scales, wrinkles and images are laid on the one with its mouth open: see mouth.laid()."""
    v, f, jaw = form["hide_v"].astype(float), form["hide_f"], form["hide_jaw"].astype(float)
    wide, middle = mouth.laid(v, jaw), v[f].mean(1)
    normal, turned = surface.normals(v, f), surface.normals(wide, f)
    inside = charts.close_by(middle, BEYOND) if name == "head" else ~charts.close_by(middle, -BEYOND)
    close = charts.close_by(middle[inside])
    used, corner = np.unique(f[inside], return_inverse=True)
    f = corner.reshape(-1, 3)
    v, wide, jaw, normal, turned = (values[used] for values in (v, wide, jaw, normal, turned))
    graph = surface.neighbors(f, len(v))

    def smooth(n):  # What lies where on the animal does not depend on single wrinkles.
        for _ in range(8):
            n = graph @ n
        return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)

    def moved(points):
        return mouth.laid(points, jaw[near.query(points)[1]])

    near, even = cKDTree(v), smooth(normal)
    places = regions.Places(v, even)
    share = regions.shares(places)
    skin = regions.values(share)
    skin.way = mouth.laid(v + ways.lines(places, share, f), jaw) - wide
    skin.agreed = ways.agreement(wide, skin.way, 1.6 * CELL[name])
    course = creases.Lines(wide, f, skin.way, CELL[name])
    say(f"{name}: the kinds of skin and the way of its wrinkles")
    mosaic = rows.lay(scales.Ground(wide, f, smooth(turned)), skin, places, [moved(line) for line in lines], moved, say)
    say(f"{name}: {len(mosaic.kind):,} scales")
    return SimpleNamespace(
        v=v, f=f[close == (name == "head")], n=normal, places=places, share=share, skin=skin, mosaic=mosaic,
        lines=course, open=seen[used], used=used, wide=wide, turned=turned, jaw=jaw, even=even,
    )  # fmt: skip


def spots(made):
    """Where each scale lies on the animal at rest."""
    m = made.mosaic
    return regions.Places(mouth.laid(m.center, made.jaw[m.vertex], back=True), made.even[m.vertex])


def painter(made, where):
    """What paints that part: atlas.bake() calls it. where comes from spots()."""
    m = made.mosaic
    color = colors.pattern(where, made.share[m.vertex], m.chance, m.kind)
    return hide.Hide(m, rows.relief(m, made.skin), color, made.lines)


def paint_hide(made, name, size, say=print):
    """The UV map and the images of one part of the hide."""
    v, f = made.wide, made.f
    kind, piece = getattr(charts, name)(made.places, f, made.share)
    uv, piece = charts.lay_out(v, f, kind, piece, name)
    fine = atlas.pixels(v, f, uv, size)
    say(f"{name}: {len(np.unique(piece))} pieces fill {atlas.covered(uv):.0%} of the image")
    for one in np.unique(piece):
        say(f"    {one}: {np.median(fine[piece == one]):.2f} mm to a pixel")
    carry = hide.carried(made.places, made.skin, made.share, made.open) | {"pixel": atlas.pixels_at(v, f, uv, size)}
    paint = painter(made, spots(made))
    images = atlas.bake(v, f, uv, size, paint, made.turned, carry=carry, openness=made.open, depth=SHADED_HIDE)
    return uv, images


def paint_piece(form, name, size):
    """The crests, the claws, the teeth or the lining of the mouth."""
    v, f, where = form[f"{name}_v"].astype(float), form[f"{name}_f"], {}
    if name == "crests":
        paint, (label, fine) = keratin.Crests(), keratin.crest_charts(v, f)
    elif name == "claws":
        number = talons.horn()[2]
        where, paint = keratin.claw_places(v, number), keratin.claw_painter()
        label, fine = keratin.claw_charts(f, number, where)
    elif name == "teeth":
        where, paint = keratin.tooth_places(), keratin.Teeth()
        label, fine = keratin.tooth_charts(f, where)
    else:
        where, paint = lining.places(v, f, form["mouth_jaw"]), lining.Lining()
        label, fine = lining.charts(f, where)
        v = mouth.laid(v, form["mouth_jaw"])
    label = atlas.tidy(f, label, len(v), smallest=12, share=0.05)
    label = atlas.straighten(f, label, len(v), rounds=6 if name in ("claws", "mouth") else 1)
    uv = atlas.unwrap(v / 1000, f, label, density=fine, margin=0.003, least=0.25)
    where = where | {"pixel": atlas.pixels_at(v, f, uv, size)}
    images = atlas.bake(v, f, uv, size, paint, surface.normals(v, f), carry=where, depth=SHADED)
    if "hollow" in images:
        images["lit"] *= images.pop("hollow")[..., None]
    return uv, images


def paint(form, out, share=1.0, only=None, say=print):
    """All images, written into the folder out, and the arrays that place them on the meshes."""
    sizes = {name: int(size * share) for name, size in SIZE.items()}
    wanted, result, folder = only or list(SIZE), {}, out / "textures"
    if set(HIDE) & set(wanted):
        lines, seen = facts(form, say)
        for name in HIDE:
            if name in wanted:
                made = prepare(form, lines, seen, name, say)
                uv, images = paint_hide(made, name, sizes[name], say)
                result |= {f"{name}_v": made.v, f"{name}_f": made.f, f"{name}_n": made.n, f"{name}_uv": uv}
                result |= {f"{name}_used": made.used, f"{name}_depth": atlas.save_small(folder, name, images, STEP)}
                say(f"{name} painted")
                del made, images
    for name in ("crests", "claws", "teeth", "mouth"):
        if name in wanted:
            uv, images = paint_piece(form, name, sizes[name])
            result |= {f"{name}_uv": uv, f"{name}_depth": atlas.save_small(folder, name, images, STEP)}
            say(f"{name} painted: {atlas.covered(uv):.0%} of the image")
    if "eyes" in wanted:
        folder.mkdir(parents=True, exist_ok=True)
        for look in ("color", "mujoco"):
            colors.eye_image(sizes["eyes"], look).save(folder / f"eyes_{look}.png")
        result["eyes_uv"] = np.tile(
            parts.eyeball(np.zeros(3), 1.0, np.array((1.0, 0, 0)), 1.0, 0.1, *face.BALL)[2], (2, 1)
        )
        say("eyes painted")
    return result
