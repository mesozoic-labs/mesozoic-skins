# Mesozoic art

Six released animals at life size, built in Blender from published measurements, and the tools that make and
export their skins.

| Animal | Size | What the size rests on | Version |
| --- | --- | --- | --- |
| [*Tyrannosaurus rex*](tyrannosaurus_rex/sculpt/) | 12.3 m long, about 9.2 tonnes | One adult, "Sue" | 0.1.0 |
| [*Triceratops horridus*](triceratops_horridus/sculpt/) | 6.8 m long, about 5.8 tonnes | A skeleton put together from about ten animals, "Hatcher" | 0.1.0 |
| [*Stegosaurus stenops*](stegosaurus_stenops/sculpt/) | 5.7 m long, about 1.7 tonnes | One young adult, "Sophie", from the scan of its mounted skeleton | 0.2.0 |
| [*Velociraptor mongoliensis*](velociraptor_mongoliensis/sculpt/) | 1.7 m long with its tail feathers, about 14.6 kg | Mostly one grown animal, IGM 100/986 | 0.1.0 |
| [*Nanaimoteuthis haggarti*](nanaimoteuthis_haggarti/sculpt/), a finned octopus | 8 m long with its arms stretched out, about 3.6 tonnes | A choice: only lower jaws are known, and estimates run from 6.6 to 18.6 m | 0.1.0 |
| [*Keuppia levante*](keuppia_levante/sculpt/), a small octopus | 32 cm long with its arms stretched out, about 170 g | One flattened fossil that shows body and arms, MSNM i26320a | 0.2.0 |

Each guide says what is known, [what had to be assumed and why](#references-and-assumptions), and which works were
used. An animal's [version](#versions) is the number of the release that last changed it.

Build a [*Quetzalcoatlus northropi* with a 10 m span](quetzalcoatlus_northropi/sculpt/) to watch a recorded glide
from the flight experiment. Its sculpt, paint and rig are available as scripts ahead of an art release.

The training models are in [mesozoic-labs](https://github.com/mesozoic-labs/mesozoic-labs). Some commands below
need that repository next to this one, in a folder named `mesozoic-labs`.

Two more repositories belong to the project: [triceratops-robot](https://github.com/mesozoic-labs/triceratops-robot),
the physical build of the 60 cm Triceratops, and [website](https://github.com/mesozoic-labs/website), the source of
[mesozoiclabs.com](https://mesozoiclabs.com).

## References and assumptions

Fossils never show a whole animal, so each sculpture also holds decisions. Every guide keeps the two apart, under the
same three headings:

- **Evidence** is what fossils, relatives and living animals show, feature by feature, with the study behind it.
  "Measured" means that a source gives the number, "estimated" that it was scaled, computed or taken from relatives.
  A guide that uses the two words says exactly how.
- **Assumptions, and why** is what no fossil decides: what was chosen, the reason, and what would also fit. Where no
  reason is on record, the guide says so.
- **References** is every work that was used, with a link where there is one, and a note if it could not be read in
  full.

| Animal | What is assumed above all | In its guide |
| --- | --- | --- |
| *Tyrannosaurus rex* | Its colors, lips that cover the teeth, no feathers, and how much flesh lies over the bones | [Evidence](tyrannosaurus_rex/sculpt/README.md#evidence), [assumptions](tyrannosaurus_rex/sculpt/README.md#assumptions-and-why), [references](tyrannosaurus_rex/sculpt/README.md#references) |
| *Triceratops horridus* | Its colors, how far its forelegs bend, the length of its brow horns, and how low its belly hangs | [Evidence](triceratops_horridus/sculpt/README.md#evidence), [assumptions](triceratops_horridus/sculpt/README.md#assumptions-and-why), [references](triceratops_horridus/sculpt/README.md#references) |
| *Stegosaurus stenops* | Its colors, a nineteenth plate, how the plates stand in the skin, and how far horn lengthened plates and spikes | [Evidence](stegosaurus_stenops/sculpt/README.md#evidence), [assumptions](stegosaurus_stenops/sculpt/README.md#assumptions-and-why), [references](stegosaurus_stenops/sculpt/README.md#references) |
| *Velociraptor mongoliensis* | Its size (one paper gives two lengths for its thigh bone), its colors, its large wings, and the length of its body feathers | [Evidence](velociraptor_mongoliensis/sculpt/README.md#evidence), [assumptions](velociraptor_mongoliensis/sculpt/README.md#assumptions-and-why), [references](velociraptor_mongoliensis/sculpt/README.md#references) |
| *Nanaimoteuthis haggarti* | Nearly everything but its lower jaw: its length, a build after one living relative, its colors, and how it swims | [Evidence](nanaimoteuthis_haggarti/sculpt/README.md#evidence), [assumptions](nanaimoteuthis_haggarti/sculpt/README.md#assumptions-and-why), [references](nanaimoteuthis_haggarti/sculpt/README.md#references) |
| *Keuppia levante* | Its fins, which can be left out, the height of its body, its colors, and how it swims | [Evidence](keuppia_levante/sculpt/README.md#evidence), [assumptions](keuppia_levante/sculpt/README.md#assumptions-and-why), [references](keuppia_levante/sculpt/README.md#references) |
| *Quetzalcoatlus northropi* | Nearly everything but part of one wing: head, neck, trunk and legs, the outline of the membranes, and its colors | [Evidence](quetzalcoatlus_northropi/sculpt/README.md#evidence), [assumptions](quetzalcoatlus_northropi/sculpt/README.md#assumptions-and-why), [references](quetzalcoatlus_northropi/sculpt/README.md#references) |

## What is here

Every finished animal has a folder of its own, laid out the same way. `ANIMAL` below stands for its name.

| Path | Contents |
| --- | --- |
| `ANIMAL/ANIMAL.blend` | The finished animal: skin, skeleton, movements, light and cameras |
| `ANIMAL/sculpt/` | The scripts that build it, with the evidence behind its anatomy |
| `ANIMAL/adult.xml`, `walk.npz` or `swim.npz`, `view.py` | The same animal in MuJoCo: a display model, its movement and a script to watch or film it |
| `ANIMAL/demo_skin/` | Its skin, exported for MuJoCo |
| [`tools/sculptkit/`](tools/sculptkit/) | The sculpting tools that every animal except the T. rex shares |
| `tools/export_skin.py` | Exports a skin from Blender to MuJoCo |
| `tools/export_web.py` | Turns a finished animal into one small `.glb` for the website |
| `tools/export_training_skin.py` | Turns the adult T. rex's skin into the light one that its training model wears |
| `tools/build_starter.py` | Builds a starter `.blend` from a skeleton exported by `mesozoic-labs` |
| `CHANGELOG.md`, `tools/release.py` | What each release changed, and the tool that gives [version numbers](#versions) |

**Large files are in [Git LFS](https://git-lfs.com)**: every `.blend`, `.skn` and texture, about 828 MB. Install Git
LFS and run `git lfs install` once before you clone. If a `.blend` is only 133 bytes long, run `git lfs pull`. To get
the large files of one animal only, clone with `GIT_LFS_SKIP_SMUDGE=1` set and then run, for example,
`git lfs pull --include "velociraptor_mongoliensis/**"`.

Git ignores `training_model/` (up to 11 MB), which you [build](#make-a-skin-for-a-training-model) from a training model.

The [license](LICENSE) is MIT. It does not cover data from others, which the guides list with their terms under *Data
from others*. The scan in `stegosaurus_stenops/sculpt/bones.npz`, for example, is under CC BY 4.0: if you pass it on,
name [its source](stegosaurus_stenops/sculpt/README.md#data-from-others).

**These animals are not the training models.** A skin fits only the skeleton it was made on, so each animal has its own
MuJoCo model. That model is for looking at: it has no gravity, contacts or motors, and no trained policy can drive it.
The T. rex's training model is its adult at 21% scale, with fewer joints and each foot 12 mm further out.

## Versions

Every release has a number, and the [changelog](CHANGELOG.md) says what it changed. An animal's version is the number of
the release that last changed it, so as long as its version stays the same, the finished animal does too. The version
stands in the table at the top and in the animal's `adult.xml`, so a copy of its folder carries it along. Files made for
the website do not: make them from a release, and write its number beside them.

To get the files of a release, switch to its number. `git switch main` takes you back:

```bash
git fetch --tags
git switch --detach 0.1.0
```

The ZIP files on the [releases page](https://github.com/mesozoic-labs/mesozoic-skins/releases) hold only placeholders
for the large files.

### Make a release

1. Write in the changelog, under *Unreleased*, what has changed. Keep each entry on one line: it becomes the text of the
   release on GitHub. A new animal also needs a row in the table at the top, with an empty last cell, and a guide that
   names its evidence, its assumptions and its references.
2. Choose the next number. Raise the middle part if an animal is new, looks different or moves differently, and the last
   part for smaller corrections. The first stays 0 for now, as in `mesozoic-labs`. Then run the tool, here for 0.3.0:

   ```bash
   python tools/release.py 0.3.0
   ```

   It gives this number to every animal whose files have changed, and to the new entries of the changelog. If you change
   more before the release is out, add that to the entries of the same number and run the same command again. That also
   sets the date to today, so run it again if you merge on a later day.
3. Commit all of it in one pull request. When you merge that, GitHub publishes the release by itself.

A check on every pull request turns red if a changed animal still has its old version. Merge only when it is green. You
can run it yourself with `python tools/release.py`. Changes to guides, scripts and tools can wait under *Unreleased* for
the next release.

## Set up

Install [Blender](https://www.blender.org/download/) 5.2 LTS or newer. The commands below run from this folder and
call `blender`. If your system does not find it, use the full path: on macOS
`/Applications/Blender.app/Contents/MacOS/Blender`, on Windows the path to `blender.exe`.

Most commands need to know which animal you mean. In a terminal on macOS or Linux, set it once:

```bash
ANIMAL=triceratops_horridus
```

## Build the large files

```bash
python3.13 -m venv venv
venv/bin/pip install bpy==5.2.6 mujoco==3.10.0 numpy numba scipy scikit-image pillow
for step in form rig skin blend; do venv/bin/python $ANIMAL/sculpt/make.py $step build/$ANIMAL; done
cp build/$ANIMAL/animal.blend $ANIMAL/$ANIMAL.blend
```

Each animal's guide explains its steps. On four cores they take:

| Animal | Time | Memory |
| --- | --- | --- |
| *Tyrannosaurus rex* | about 6 minutes | up to 2.5 GB |
| *Triceratops horridus* | about 15 minutes | up to 4.3 GB |
| *Stegosaurus stenops* | about 23 minutes | up to 3.5 GB |
| *Velociraptor mongoliensis* | about 8 minutes | up to 3.3 GB |
| *Nanaimoteuthis haggarti* | about 9 minutes | up to 2.5 GB |
| *Keuppia levante* | about 14 minutes | up to 2.5 GB |

A rebuilt animal can differ from the file here by a few triangles, too little to see. Then [export](#export) the skin,
so that MuJoCo can show it.

## Watch an animal in MuJoCo

In a Python environment with `mujoco`, `imageio` and `imageio-ffmpeg`, such as the one for `mesozoic-labs` with its
`viz` extra (`pip install -e ".[viz]"` in the root of that repository):

```bash
python $ANIMAL/view.py                          # move in a window
python $ANIMAL/view.py --film film.mp4          # save the movement as a video
python $ANIMAL/view.py --film pose.png --still  # save a picture of it at rest
```

On macOS, open the window with `mjpython $ANIMAL/view.py`. On Linux without a screen, set `MUJOCO_GL=egl` to film.
`python $ANIMAL/view.py --help` lists the cameras: add `--camera ahead` to film from the front. All animals but the
T. rex also have named poses, which the help lists too: add a name after `--still`. Close-ups of a face look cleaner
without shadows: press S in the window to turn them off.

The movements are animated, not simulated. Each guide says where its speed, stride and timing come from, and what was
drawn by eye.

## Render an animal in Blender

Open its `.blend` and press F12. The scene is lit, and the Stage collection renders even while its eye icon is off. It
has two or more cameras, and the one that renders at first follows the moving animal. To switch, show the Stage
collection, select another one and choose View > Cameras > Set Active Object as Camera.

It uses Cycles on the CPU, where one picture takes several minutes. If you have a supported graphics card, turn it on
under Preferences > System and choose GPU Compute in the Render properties. For a quick look, lower the samples or the
resolution there.

Every `.blend` is organized the same way, the starter included:

| Collection | Contents |
| --- | --- |
| Rig | The MuJoCo skeleton, one bone per body. *Nanaimoteuthis* has 16 more: eight [handles](nanaimoteuthis_haggarti/sculpt/README.md#open-the-web-in-blender) that open its web, and a hidden helper for each arm |
| Skin | The skin, weighted to the bones, unwrapped and textured. Everything here is exported |
| Reference | A locked copy that the exporter can take missing bone weights from |
| Stage | Finished animals only: surroundings, light and cameras |

Reference and Stage are hidden while you work. Click the eye icon in the Outliner to show them.

The rig of a finished animal has two animations, those of *Stegosaurus* and *Keuppia* three, and that of a starter only
the first. To switch, click the skeleton, open the Animation workspace, change Dope Sheet to Action Editor and pick one
from the list:

- `range_of_motion` moves each joint through its range, with markers that name the joint. Use it to check how a
  sculpt deforms. It is active when you open the file.
- `recorded_motion` is the walk or the swim. Set the end frame to its last one to play it: 204 for the T. rex and the
  Triceratops, 144 for *Stegosaurus*, 336 for the Velociraptor, 576 for *Nanaimoteuthis*, 324 for *Keuppia*. Render >
  Render Animation saves the frames in a `render` folder beside the file. Without a graphics card, all of them can take
  a day or more.
- `poses`, only in *Stegosaurus* and *Keuppia*, shows their named poses, one on each of the frames 1 to 5.

## Change a skin

1. Choose `range_of_motion` and go to frame 1, where the skeleton is at rest.
2. **Sculpt.** Both ways keep the bone weights and the UV map:
   - Finished animal: sculpt its meshes directly, with Dyntopo off and without Remesh. The large ones already have up to
     366,000 vertices, and a Multires modifier on one of them runs out of memory on a 16 GB computer.
   - Starter: add a Multires modifier to a mesh in **Skin**, move it above the Armature modifier and set its
     *Quality* to 2, which needs half the memory. Save, press Subdivide two or three times and sculpt. The export
     uses the modifier's *Levels Viewport*.
3. **Paint.** Use Texture Paint mode. Each mesh already has an image connected to **Base Color**.
   MuJoCo's renderer ignores normal and roughness maps, so paint wrinkles and scales into the color.
   Save the image, or pack it with Image > Pack, before you close Blender.

   Some meshes have two color images: the hide of the T. rex, every mesh of the Triceratops, every mesh of *Stegosaurus*
   but its teeth, every mesh of *Keuppia* but its suckers, and the eyes of the Velociraptor and *Nanaimoteuthis*.
   Blender renders the one connected to Base Color, with the fine relief added as bumps. MuJoCo and the website get the
   one in the node named `MuJoCo`, which has the shading of scales and folds painted in, and in the eyes a spot of
   light. Paint a change into both.
4. Return to Object Mode, save and export.

Commit the `.blend` when you have painted or sculpted it by hand, and give the animal a [new version](#make-a-release).
Git ignores `training_model/`, so first save a skin that you started there in a folder of its own.

Leave the bones where they are and keep their names. They must match MuJoCo.

You can also replace, split, join or delete the meshes. Each needs:

- one material, with a Principled BSDF whose Base Color is a plain color or an image. To give MuJoCo a different
  image, put it in an Image Texture node named `MuJoCo`. It needs no connection
- a UV map, if it has an image. *UV > Smart UV Project* makes one. Untick *Correct Aspect*
- an Armature modifier that points to `rig`, and vertex groups named after the bones. If a tool dropped all the groups,
  the export tells you and can copy them from the nearest point on the reference copy. Where two parts touch, as teeth
  and beak do in a closed mouth, some points then follow the wrong one. Give each such part a single group instead,
  named after its bone, with weight 1

To turn a node-based material into an image, add an Image Texture node with a new image of up to about
4096 x 4096, leave that node selected, and press Bake in the Render properties. The starter is set to bake
color only. Then connect the new node to Base Color.

MuJoCo smooths shading across a mesh but not across UV seams, so a coarse mesh can show a faint crease
there. Put seams on the belly and inner legs, or subdivide. If a part looks inside out in MuJoCo, use
*Mesh > Normals > Recalculate Outside*.

## Export

In Blender's Scripting workspace, open `tools/export_skin.py` and press the play button (Run Script). It
writes a `demo_skin` folder beside the `.blend`, or shows what to fix. To copy missing weights, first set
`FILL_WEIGHTS = True` at the top of the script. From a terminal, where `--fill-weights` does the same:

```bash
blender $ANIMAL/$ANIMAL.blend --background --python-exit-code 1 \
    --python tools/export_skin.py -- --output $ANIMAL/demo_skin
```

`adult.xml` picks up the new skin the next time you run `view.py`. It lists the meshes by name, so if you add, rename or
remove one, change its `<skin>`, `<material>` and `<texture>` lines too.

To adjust the highlights, set the custom properties `mujoco_specular` and `mujoco_shininess` on the
material, each from 0 to 1. The exporter saves them in `skin.json`; copy them to the `<material>` lines of `adult.xml`.

## Show an animal on the website

The website has two places for these animals:

- Its page [Play](https://mesozoiclabs.com/play) takes an animal straight from its folder here: `adult.xml`, `walk.npz`
  and `demo_skin/`. The website's
  [README](https://github.com/mesozoic-labs/website#add-an-animal-or-a-robot-to-play) says how. The T. rex is there
  already. The Triceratops, the Stegosaurus and the Velociraptor work too, if you add `--texture 1536` for the
  Stegosaurus and `--texture 1024` for the Velociraptor to keep their files under the page's limit. Fine dotted lines
  then show where two meshes of the Triceratops or the Stegosaurus meet. Play is made for animals that walk, so the two
  octopuses do not fit in.
- The 3D viewer on every animal's own page still loads the lighter training models. The files for it are described next.

### Export for the 3D viewer

`tools/export_web.py` turns a finished `.blend` into one small `.glb` file with the full skin.

Install these once, besides Blender:

1. [Node.js](https://nodejs.org) 18 or newer
2. gltfpack, which makes the file small: `npm install --global gltfpack@1.3.0`

Then run this, with the options for your animal from the table below. Without them, the files of the Velociraptor and
the Stegosaurus get too large and the tool stops:

```bash
blender --background --python-exit-code 1 --python tools/export_web.py -- \
    $ANIMAL/$ANIMAL.blend build/$ANIMAL.glb
```

It takes less than a minute and does not change the `.blend`. The Python environment from
[Build the large files](#build-the-large-files) works too:
`venv/bin/python tools/export_web.py $ANIMAL/$ANIMAL.blend build/$ANIMAL.glb`. There, Blender prints two errors about
Draco and MeshOptimizer. They are harmless, because gltfpack does that work.

The tool prints the file's name, size, SHA-256 and dimensions. The viewer will need them once it shows these files. Do
not commit the `.glb`: [attach it](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository#editing-a-release)
to the release whose number is the animal's [version](#versions).

What the tool takes from the `.blend`:

- every mesh in **Skin**, in the rest pose. The meshes must follow the rules under [Change a skin](#change-a-skin)
- the picture that MuJoCo gets, so the scales and folds painted into it show without a bump map
- `mujoco_shininess` as the shine. Higher is glossier
- the front of each triangle, as in MuJoCo. Only meshes of thin leaves, such as a coat of feathers, show from both sides

It aims at 150,000 triangles and pictures up to 4096 pixels wide, unless you choose more or fewer with `--triangles` and
`--texture`. `--keep NAME` spares a mesh from thinning. The flight feathers of the Velociraptor need that: thinned,
their layers cut through each other. These options give a good file for each animal:

| Animal | Options | File | Triangles |
| --- | --- | --- | --- |
| *Tyrannosaurus rex* | none | 2.7 MB | 149,996 |
| *Triceratops horridus* | `--texture 3072` | 2.5 MB | 149,994 |
| *Stegosaurus stenops* | `--texture 3072` | 3.0 MB | 149,991 |
| *Velociraptor mongoliensis* | `--texture 2560 --keep quills --triangles 260000` | 4.4 MB | 259,982 |
| *Nanaimoteuthis haggarti* | `--texture 2048` | 1.5 MB | 179,338 |
| *Keuppia levante* | none | 3.0 MB | 183,033 |

For the T. rex, more or less looks like this:

| Version | Options | File | Triangles | Extra memory in the browser |
| --- | --- | --- | --- | --- |
| Everything | `--triangles 1000000` | 4.4 MB | 508,598 | about 205 MB |
| **Normal** | | **2.7 MB** | **149,996** | **about 175 MB** |
| Light | `--triangles 50000 --texture 2048` | 0.7 MB | 49,996 | about 55 MB |

The extra memory is what a test page needed on top of the training model's small file, measured in Chromium on Linux.
No real phone has been tested yet.

Pictures matter more than triangles: close up, the light version loses the small scales but keeps its outline. One
normal file per animal is enough. The tool stops if a file is larger than 5 MB.

## Update the skin of the T. rex's training model

The T. rex's training model wears a light copy of the adult's skin: 37,400 triangles and a 1024 x 1024 hide texture,
2.4 MB in all. The training models of the other animals wear simpler skins that scripts in `mesozoic-labs` draw on
their own skeletons, so a change here does not reach them. After you change the adult T. rex, export its skin as above,
then:

```bash
venv/bin/python tools/export_training_skin.py tyrannosaurus_rex/tyrannosaurus_rex.blend \
    ../mesozoic-labs/environments/tyrannosaurus_rex/anatomical/assets/tyrannosaurus_rex_anatomical.xml \
    ../mesozoic-labs/environments/tyrannosaurus_rex/anatomical/assets/skins --textures tyrannosaurus_rex/demo_skin
```

Then record the new skin: raise the T. rex's `visual_revision` in `configs/plant_versions.toml` and run these in the
root of `mesozoic-labs`. The last one takes a few minutes.

```bash
python -m environments.shared.plant_contract --write
python -m environments.shared.species_catalog
python -m environments.shared.harnesses.digest_snapshot --block-optional-backends --write
```

A skin changes only the look, so trained policies keep working.

## Make a skin for a training model

To design a different skin, start from a `.blend` of the training model. The commands work for every animal in the
`environments` folder of `mesozoic-labs` except the *Compsognathus*, which has no skin. In the root of that repository,
with its [environment](https://github.com/mesozoic-labs/mesozoic-labs#getting-started) active:

```bash
python -m environments.shared.scripts.demo_skin rig --species $ANIMAL \
    --embodiment anatomical --output ../mesozoic-skins/training_model/rig.npz
cd ../mesozoic-skins
blender --background --factory-startup --python-exit-code 1 --python tools/build_starter.py -- \
    training_model/rig.npz training_model/starter.blend
```

Change `training_model/starter.blend` as described above, [export](#export) it to `training_model/demo_skin` and take a
picture of it from the root of `mesozoic-labs`:

```bash
python -m environments.shared.scripts.demo_skin render --species $ANIMAL --embodiment anatomical \
    --skin ../mesozoic-skins/training_model/demo_skin --output still.png
```

For the T. rex, you can also turn it in a window. On macOS, use `mjpython` instead of `python` for this command:

```bash
python -m environments.tyrannosaurus_rex.scripts.view_model --embodiment anatomical \
    --skin ../mesozoic-skins/training_model/demo_skin
```

If the training model's skeleton changes, MuJoCo refuses the old skin and names the bodies that moved. Export
the skeleton again, build a starter under a new name and move your meshes over:

1. In the new file, delete the meshes in **Skin** and make that collection active.
2. Use File > Append to bring in your meshes from the old `.blend`. Their old rig comes along as `rig.001`.
3. In the Outliner, right-click `rig.001`, choose *ID Data > Remap Users* and pick `rig`. `rig.001` then disappears.
   If you append the meshes one at a time, do this for each extra rig.
