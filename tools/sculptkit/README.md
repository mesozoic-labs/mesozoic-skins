# sculptkit

The shared tools behind the animals in this repository that are newer than the T. rex. An animal is a set of scripts in
its own `sculpt/` folder that use this kit. Sculpting is in **millimeters at life size**, finished meshes and bones are
in **meters**. +x is forward, +y the animal's left, +z up, and the ground is at z = 0.

| Module | What it does |
| --- | --- |
| `field.py` | Sculpt with distances. Shapes (`ellipsoid`, `tube`, `sweep`, `loft`, `sheet`, `plate`, `volume`) blend into one surface. `bump`, `crease` and `floor` add detail. Every shape is mirrored to the right side unless you give `side`. Only a `volume` stays as it is unless you give `side=0` |
| `surface.py` | Turn a field into an even triangle mesh (`carve`), find hollows (`cavities`, `shelter`) and carry values smoothly over a surface (`Spread`) |
| `pattern.py` | What skin is painted with: `noise`, `wrinkles`, scales of any size mix (`scatter`, `Mosaic`, `dome`), colors |
| `atlas.py` | Lay a mesh out flat (`unwrap`), paint it pixel by pixel (`bake`) and save the images |
| `parts.py` | Eyes, anything turned on a lathe, and the weights of loose stiff pieces such as hooves |
| `feathers.py` | What a coat of feathers needs: which way they point (`flow`), a place in the image for each (`lay_out`), and all of them in one mesh (`merged`) |
| `rig.py` | Bones, skin weights (`weigh`, `blur`), the bone whose flesh is nearest (`owners`), the MuJoCo display model, posing (`Reach`), where the ground pushes in a walk (`push`), and the files for Blender and MuJoCo |
| `studio.py` | Photographs in Blender: light, materials, ground, cameras, and quick `clay` pictures while sculpting |
| `build.py` | Put the `.blend` together, and the display model beside its skin pack |
| `steps.py` | What the scripts of every animal share: the command line and the files between the steps |
| `tracks.py` | The ground of the `.blend` takes a print wherever a foot of the recorded walk comes down. For that an animal's `stage.py` says in a function `press` what one step does to the ground, and its `make.py` gives it to `tread()` before `build.finish()` |
| `viewer.py` | Watch or film the display model |

## How the skin gets its weights

The `rigging.py` of each animal says how much each place of the skin moves with each bone. The Velociraptor and the
octopus work that out from where a place lies. The Triceratops first gives every place to a part of the body and marks
the skin between two parts as free. There `weigh` lets the skin share the movement of both, evenly over the surface and
never through the air. So a leg cannot pull at the belly that it only comes close to. `blur` makes the result softer.

A bone can list its flesh as cylinders. `owners` tells for any point which of these bones has the nearest flesh. The
Velociraptor and the Triceratops find out with it how heavy each bone is.

## Joints, cameras and surroundings

A joint is a hinge in degrees, or with `"slide"` as its fifth entry a slide in meters. `sweep` shows every joint at both
limits. With many joints alike, name groups that move together, and put a minus before a joint that has to go the other
way, such as its mirror image.

A camera on a bone hides how the animal sways, because it sways along. A camera given to `write_model` through `world`
stands beside the animal, and the viewer moves it on evenly while a motion plays. If the surroundings look the same
again after the way of one loop, pass `repeats=True` to `viewer.run`. Then the motion starts over in the same place, and
nobody sees it. Name the poses that `view.py --still` can hold in `stills`. They are the `keys` given to `write_model`.

A recorded motion is a loop. Its file, `walk.npz` or `swim.npz`, ends with the first pose again, as far forward as the
loop goes. The website finds the end of a walk by that.

## What the exporters expect

`tools/export_skin.py` and `tools/export_web.py` take every mesh in the "Skin" collection. Each needs one material whose
Principled BSDF is connected straight to the output, a picture or plain color in Base Color, a UV map if it has a
picture, and vertex groups named after the bones. `studio.skin_material` and `studio.plain_material` make such
materials. A second picture in a node named `MuJoCo` goes to MuJoCo and the website, which have no bump maps.

MuJoCo does not draw the back of a skin's triangles, and the website draws it only for a mesh of thin leaves such as a
coat of feathers. Anything thin that is seen from both sides, such as a flight feather, must be a closed blade with two
faces. Feathers that lie on the body can be single sheets.
