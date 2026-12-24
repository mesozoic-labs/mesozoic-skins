# sculptkit

The shared tools behind the animals in this repository that are newer than the T. rex. An animal is a set of scripts in
its own `sculpt/` folder that use this kit. Sculpting is in **millimeters at life size**, finished meshes and bones are in
**meters**. +x is forward, +y the animal's left, +z up, and the ground is at z = 0.

| Module | What it does |
| --- | --- |
| `field.py` | Sculpt with distances. Shapes (`ellipsoid`, `tube`, `sweep`, `loft`, `sheet`, `plate`, `volume`) blend into one surface. `bump`, `crease` and `floor` add detail. Every shape is mirrored to the right side unless you give `side` |
| `surface.py` | Turn a field into an even triangle mesh (`carve`), find hollows (`cavities`, `shelter`) and carry values smoothly over a surface (`Spread`) |
| `pattern.py` | What skin is painted with: `noise`, `wrinkles`, scales of any size mix (`scatter`, `Mosaic`, `dome`), rows of `plates`, colors |
| `atlas.py` | Lay a mesh out flat (`unwrap`), paint it pixel by pixel (`bake`) and save the images |
| `parts.py` | Eyes, claws and anything turned on a lathe |
| `feathers.py` | What a coat of feathers needs: which way they point (`flow`), a place in the image for each (`lay_out`), and all of them in one mesh (`merged`) |
| `rig.py` | Bones, skin weights (`owners`, `slab`, `weigh`), the MuJoCo display model, posing (`Reach`), and the files for Blender and MuJoCo |
| `studio.py` | Photographs in Blender: light, materials, ground, cameras, and quick `clay` pictures while sculpting |
| `build.py` | Put the `.blend` together, and the display model beside its skin pack |
| `tracks.py` | The ground of the `.blend` takes a print wherever a foot of the recorded walk comes down. For that an animal's `stage.py` says in a function `press` what one step does to the ground, and its `make.py` gives it to `tread()` before `build.finish()` |
| `viewer.py` | Watch or film the display model |

## How the skin gets its weights

Each bone lists the flesh that moves with it, as cylinders. `owners` gives every vertex to the bone whose flesh is
nearest. `slab` marks the skin around each joint as free, and `weigh` lets those parts share the movement of their
neighbors, evenly over the surface and never through the air. A leg cannot pull at the belly it only comes close to.

## Joints, cameras and surroundings

A joint is a hinge in degrees, or with `"slide"` as its fifth entry a slide in meters. `sweep` shows every joint at both
limits. With many joints alike, name groups that move together, and put a minus before a joint that has to go the other
way, such as its mirror image.

A camera on a bone hides how the animal sways, because it sways along. A camera given to `write_model` through `world`
stands beside the animal, and the viewer moves it on evenly while a motion plays. If the surroundings look the same again
after the way of one loop, pass `repeats=True` to `viewer.run`. Then the motion starts over in the same place, and nobody
sees it. Name the poses that `view.py --still` can hold in `stills`. They are the `keys` given to `write_model`.

## What the exporters expect

`tools/export_skin.py` and `tools/export_web.py` take every mesh in the "Skin" collection. Each needs one material whose
Principled BSDF is connected straight to the output, a picture or plain color in Base Color, a UV map, and vertex groups
named after the bones. `studio.skin_material` and `studio.plain_material` make such materials. A second picture in a node
named `MuJoCo` goes to MuJoCo and the website, which have no bump maps.

MuJoCo does not draw the back of a skin's triangles. Anything thin that is seen from both sides, such as a flight
feather, must be a closed blade with two faces. Feathers that lie on the body can be single sheets.
