# sculptkit

The shared tools behind the animals in this repository that are newer than the T. rex. An animal is a set of scripts in
its own `sculpt/` folder that use this kit. Sculpting is in **millimeters at life size**, finished meshes and bones are
in **meters**. +x is forward, +y the animal's left, +z up, and the ground is at z = 0.

To start a new animal, begin with the `make.py` and `view.py` of the one most like it. `make.py` hands the steps `form`,
`rig`, `skin`, `blend` and `model` to `steps.run`, and the [front page](../../README.md#build-the-large-files) calls
them by these names. Add the new `sculpt/` folder to `src` in `ruff.toml`. Otherwise `ruff check` takes the animal's own
modules for packages from elsewhere and wants the imports in another order.

| Module | What it does |
| --- | --- |
| `field.py` | Sculpt with distances. Shapes (`ellipsoid`, `tube`, `sweep`, `loft`, `sheet`, `plate`, `volume`) blend into one surface. `bump`, `crease` and `floor` add detail. Every shape is mirrored to the right side unless you give `side`. Only a `volume` stays as it is unless you give `side=0` |
| `surface.py` | Turn a field into an even triangle mesh (`carve`), find its hollows (`cavities`, `shelter`, `openness`) and its open edges (`loops`), and carry values smoothly over a surface (`Spread`) |
| `pattern.py` | What skin is painted with: `noise`, `wrinkles`, scales of any size mix (`scatter`, `Mosaic`, `dome`), colors |
| `atlas.py` | Lay a mesh out flat (`unwrap`), paint it pixel by pixel (`bake`) and save the images |
| `parts.py` | Eyes, anything turned on a lathe, and the weights of loose stiff pieces such as hooves |
| `feathers.py` | What a coat of feathers needs: which way they point (`flow`), a place in the image for each (`lay_out`), and all of them in one mesh (`merged`) |
| `rig.py` | Bones, skin weights (`weigh`, `blur`), the bone whose flesh is nearest (`owners`), the MuJoCo display model, posing (`Reach`), where the ground pushes in a walk (`push`), and the files for Blender and MuJoCo |
| `studio.py` | Photographs in Blender: light, materials, ground, cameras, and quick `clay` pictures while sculpting |
| `build.py` | Put the `.blend` together, and the display model beside its skin pack |
| `steps.py` | What the scripts of every animal share: the command line and the files between the steps |
| `tracks.py` | The ground of the `.blend` takes a print wherever a foot of the recorded walk comes down. For that an animal's `make.py` gives `tread()`, before `build.finish()`, a function `press` that says what one step does to the ground: one of its own in `stage.py`, as the Velociraptor has, or that of `mud.Prints` |
| `viewer.py` | Watch or film the display model |

## Large animals on four legs

These modules are for an animal with thick scaly skin, hooves and horn. They hold none of its numbers. Its scripts hand
them in, mostly as the part of `adult.json` that describes a foot, a horn or a walk. The text at the top of each module
says what the numbers are called, their units and which way they count. The small lengths that stand in the code follow
`size`. It is 1 for a hind foot 55 cm long, a horn 90 cm long, a beak 25 cm long or a hoof 10 cm long, and 0.5 for one
that is half as long.

| Module | What it does |
| --- | --- |
| `frames.py` | Describe a skull, a foot or a horn level in its own `Frame`, and add it to the animal where it belongs |
| `limbs.py` | The flesh of a leg (`limb`, `relief`), the `column` of a foot, its toes, hooves and pads |
| `folding.py` | Folds of thick skin: around a limb or a tail (`rings`), down the side of the body (`flank`), in the bend of a joint, in a web of loose skin, around the vent |
| `horns.py` | Horns, spikes and thin plates (`Cone`): their mesh, the skin at their foot, and the skin that they hide |
| `jaws.py` | A mouth that opens: the cut between the lips, the hollow behind it, and how the skin goes with the jaw |
| `eyes.py` | An eye between thick lids (`Eye`), and the folds along them. It suits a ball that about fills its socket. The Triceratops, with a small ball in a wide socket, has lids of its own in its `face.py` |
| `mesh.py` | Lay a mesh on the form (`carve`) once its boxes hold the whole body (`fits`), cut it, thin it out, and tell the distance to it (`Solid`) |
| `patches.py` | Which kind of skin covers each place. Where two kinds meet, their numbers mix |
| `scales.py`, `layout.py` | Scales that are drawn one by one: how they share the skin, where they lie along folds, in rows and around larger ones, and how they stand out (`Relief`) |
| `fibers.py` | The paint of horns, beaks and hooves |
| `joints.py`, `masses.py` | Joints, how the skin goes with them (`divided`, `leg`, `chain`, `among`) and with no more than four bones at a place (`few`), and how heavy each part is |
| `walk.py` | The walk: feet that roll over the ground, and a body that keeps its balance over them. Also poses at rest |
| `plants.py`, `mud.py` | Ferns, horsetails, cycads, conifers, twigs and dead wood for the stage, and damp ground that takes prints |

Sculpt the skin in one field, and each horn, beak and hoof in a field of its own, because they become meshes of their
own. `jaws.skin` lays the mesh of the skin with the mouth wide open and closes it again. If the mouth stays closed, take
`mesh.carve`. `horns.visible` tells which skin can be seen beside the horn. Leave out the rest before `atlas.lay_out`
cuts the skin into charts. `layout.lay` lays the scales on the finished mesh, and `scales.Relief` gives them their form.
Their colors, and the finer relief on them, come from a painter of the animal's own.

`walk.Walk` wants a model with its masses (`masses.loaded`), what its bones are called (`Names`), the numbers of the
walk, and the skin of the left foot and hand on which it rolls. Hind legs and forelegs may differ in length and in how
long they stand, and neck and tail may have any number of pieces. It prints how far the feet miss their prints. If that
is more than a tenth of a millimeter, a joint of a leg has reached its limit. Widen the limit, or change the height of
the body or the place of the print. Beyond 1 mm the walk stops with an error, and so does `rig.write_rig` when a joint
leaves its range.

Every scale that `layout.lay` draws costs time and memory. A hide of 12 square meters with 610,000 scales 5 mm wide took
two minutes and 1 GB, and 1.4 million smaller ones took five minutes and 2 GB. In one image of 4,096 pixels a pixel of
such a hide is more than 1 mm wide, so scales under 5 mm would hardly show. If memory runs out while the hide is
painted, give `atlas.bake` a smaller `chunk`.

Some of these tools have a relative among the others:

| Usually | For large animals |
| --- | --- |
| `surface.carve` lays an even grid through the form, which is quick and does for smooth ones | `mesh.carve` puts small triangles where fine forms need them, and only there |
| `pattern.scatter` and `pattern.Mosaic` lay small scales, all about round, in a fifth of the time | `layout.lay` and `scales.Mosaic` give each scale a width, corners and a wavering border of its own |
| `rig.turn` turns everything by one angle about x, y or z | `jaws.turned` lowers each place of the jaw by an angle of its own |
| `atlas.save_images` writes PNG files | `atlas.save_small` writes smaller files, as JPEG and with a relief in fixed steps |
| `studio.clay` takes pictures of one size, all in the same light | `studio.clay_page` takes rows of several sizes, and the light goes with the camera |

## Animals on two legs

A heavy animal on two legs with scaly skin takes most of the modules above as they are. Its arms count as forelegs. From
`limbs.py` it takes `limb` and `relief`, the flesh of a leg. The rest of that module makes feet like columns with
hooves. Two more modules are for it:

| Module | What it does |
| --- | --- |
| `biped.py` | The walk of a heavy animal that stands on its toes, made from the parts of `walk.py`, and poses at rest |
| `claws.py` | A curved claw (`Claw`), as a mesh and as a `Cone`, so that `horns.collar` lays the skin at its foot and `fibers.Horn` can paint it. A tooth is a claw with a sharper `keel` and no `groove`, and one like a blade has a `size` of its own |

`biped.Walk` wants what its leg and the two bones of each toe are called (`Leg`), the numbers of the walk, and the skin
of the left foot, which `underfoot` picks out by the weights. `joints.among` shares the skin of a foot among its toes,
and `joints.chain` that of one toe among its bones. The toe that you name first leads, so take the middle one. The
others stay in their prints and leave the ground a little sooner. All of them roll off well if their middle joints lie
on one line across the foot and their roots at one height.

How far ahead of the hips a foot lands is not among the numbers. It follows from where the weight lies, and the walk
prints it. If a foot misses its print, lower the hips, or make the stride or the time on the ground shorter. Give it
the numbers `soft`, or it flies in fast and stops dead on its print. Arms and a jaw have no course in here: add theirs
to `turns` before you call the walk. A leg with seven joints, three each at hip and ankle, can hold its foot in many
ways and stays near the turns that you give it there. That keeps the knees clear of the belly.

The Velociraptor has relatives of both in its own folder:

| For a heavy animal | For a small quick one with feathers |
| --- | --- |
| `biped.py` moves the body as the ground pushes, and finds the softest way of a leg through the air. The head goes along | Its `gait.py` lets every joint follow waves and poses that were drawn for this one animal, on two toes and with 60 poses a second. The head stays still in space, as in many birds |
| `horns.collar` makes the skin at the foot of a claw a part of the whole skin | Its `claws.py` lays a rolled edge 1 to 2 mm thick around each claw, a mesh of its own. The mesh of the skin would be too coarse for it |

## How the skin gets its weights

The `rigging.py` of each animal says how much each place of the skin moves with each bone. The Velociraptor, the
Stegosaurus and the two octopuses work that out from where a place lies. The Triceratops first gives every place to a
part of the body and marks the skin between two parts as free. There `weigh` lets the skin share the movement of both,
evenly over the surface and never through the air. So a leg cannot pull at the belly that it only comes close to. `blur`
makes the result softer. `joints.divided` does both for any animal with four limbs, legs or arms. Where two sides of the
skin lie close together, as in a thin web or in the pocket behind it, work from places instead, as the Stegosaurus does.

A bone can list its flesh as cylinders. `owners` tells for any point which of these bones has the nearest flesh. The
Velociraptor and the Triceratops find out with it how heavy each bone is.

## Joints, cameras and surroundings

A joint is a hinge in degrees, or with `"slide"` as its fifth entry a slide in meters. `sweep` shows every joint at both
limits. With many joints alike, name groups that move together, and put a minus before a joint that has to go the other
way, such as its mirror image.

A camera on a bone hides how the animal sways, because it sways along. A camera given to `write_model` through `world`
stands beside the animal, and the viewer moves it on evenly while a motion plays. If the surroundings look the same
again after the distance that one loop covers, pass `repeats=True` to `viewer.run`. Then the motion starts over in the
same place, and nobody sees it. Name the poses that `view.py --still` can hold in `stills`. They are the `keys` given to
`write_model`.

A recorded motion is a loop. Its file, `walk.npz` or `swim.npz`, ends with the first pose again, as far forward as the
loop goes. The website finds the end of a walk by that.

`build_starter.key_poses` adds poses at rest to the `.blend` as a third animation, as in the Stegosaurus. If the ground
takes prints, key the rig's property `way` there at `tracks.NOWHERE`. Otherwise the ground keeps the prints of the walk
that was looked at before.

## Soft animals of the sea

An octopus swims with its mantle ahead and its arms behind. The mantle may point toward +x or toward -x. If it is -x,
`way`, the distance that a loop covers, is a negative number everywhere: in `swimming`, in `sea.snow` and in
`rig.write_rig`. There are no bones to start from. The arms are lines with two directions that go along with them, and a
distance from the mouth says where a sucker stands, where a joint lies and how thick the arm is there. The last four of
these modules are of use for any animal.

| Module | What it does |
| --- | --- |
| `arm.py` | The arms: bend them (`laid`), ask for any place on them (`Arm.at`) or where on them a point lies (`Arm.beside`), and draw their section (`outline`) and the thin end that is a plain tube (`free_end`) |
| `cups.py` | Suckers: where they stand on the skin (`Skin`, `places`), how each of them leans (`Cup`), room between neighbors (`make_room`), one mesh of all of them (`meshed`) and their image (`picture`) |
| `strips.py` | Lay the sides of eight arms side by side in an image. They get up to about a third more of it than when Blender packs them |
| `creases.py` | Patterns of soft skin: wrinkles that flow around whatever is in their way (`Lines`), fine `grain`, spots such as color cells (`dots`) |
| `soft.py` | Joints without bones: the sections of an arm (`segment`) and what follows them (`shares`), suckers that ride on the skin (`standing`), a mantle that breathes, a funnel, waves along an arm (`bent`) |
| `swimming.py` | A loop of swimming: strokes without corners (`Cycle`), a body that gains speed with each of them (`Glide`), cameras that travel along, and still flakes that show the speed (`snow`) |
| `sea.py` | The same water in Blender: light from above, `haze`, flakes, `Lamps` beside the camera, a glint in the eye, and skin that light soaks into (`soft_skin`) |
| `dense.py` | The same as `field.py`, but quicker with thin sheets such as a web |
| `crossing.py` | Find where a skin passes through itself or through something else |
| `measure.py` | Measure a finished mesh (`Probe`, `volume`), look for faults in it (`closed`), see whether its colors change at a cut (`Paint.seams`), and print all that beside what was wanted (`Table`) |
| `tones.py` | Colors in which equal steps look equally large (`L*a*b*`), and the way to them and back |

Sculpt mantle, head and the bases of the arms in one field, mesh it, and let the arms go on from its open edges
(`surface.loops`) to their tips. `free_end` does that for a plain round arm. A web or the lip of a funnel that is as
thin as the voxels of its grid can come out passing through itself. Give such parts a box of their own in `mesh.carve`,
with voxels about half as wide as their thinnest place, and look for mistakes with `crossing.itself`. Suckers come after
that, because they stand on the finished skin. `make_room` knows only the arm that it is given, so look with
`crossing.pierced` for suckers of two arms that touch. Everything here gets its lengths from the caller and fits an
animal of any size. Other modules have usual values that suit large ones. A small animal needs a `blend` of a few mm for
each shape of `field.py` instead of 20, and thin arms need more `iterations` in `atlas.unwrap`.

Some of these tools have a relative among the others:

| Usually | For soft animals |
| --- | --- |
| `shelter` asks the field how open a place is, which is quick | `openness` looks around in a finished mesh, also between thin folds |
| `pattern.wrinkles` squeezes all skin in one direction | `creases.Lines` lets the wrinkles run around an eye and along an arm |
| `parts.rigid_weights` gives each hoof to one bone | `soft.standing` moves each sucker like the skin under it |
| `masses.loaded` weighs the finished meshes around each bone | `soft.block` and `soft.segment` weigh flesh along a line, without a mesh |
| `rig.Reach` puts a foot exactly on its place | `soft.bent` and `soft.aimed` bend a chain of joints, section by section |
| `rig.camera` is level and aims at a point | `swimming.camera` may look and lean any way |
| `studio.hazy` puts the haze into the materials of a stage | `sea.haze` works on the finished picture, because the animal sinks into the blue as well and its materials get exported |

## What the exporters expect

`tools/export_skin.py` and `tools/export_web.py` take every mesh in the "Skin" collection. Each needs one material whose
Principled BSDF is connected straight to the output, a picture or plain color in Base Color, a UV map if it has a
picture, and vertex groups named after the bones. `studio.skin_material` and `studio.plain_material` make such
materials. A second picture in a node named `MuJoCo` goes to MuJoCo and the website, which have no bump maps.

MuJoCo does not draw the back of a skin's triangles, and the website draws it only for a mesh of thin leaves such as a
coat of feathers. Anything thin that is seen from both sides, such as a flight feather, must be a closed blade with two
faces. Feathers that lie on the body can be single sheets.
