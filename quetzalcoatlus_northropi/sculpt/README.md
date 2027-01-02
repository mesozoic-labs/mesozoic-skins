# How the flying *Quetzalcoatlus northropi* was made

At rest the tips of the wings are **10.00 m apart**. The bill reaches 3.95 m ahead of the shoulders. The longest toes
reach another 2.25 m behind them. Look closely at the hand. Three small claws project ahead of the wing. The fourth
finger runs out toward the tip, supporting a thin, curved membrane.

The sculpt shares a skeleton with the [flight experiment](https://github.com/mesozoic-labs/mesozoic-labs/tree/main/environments/quetzalcoatlus_northropi).
The experiment supplies the poses. This repository provides the shape, color, lights and cameras. This is an
experimental build with no numbered art release yet.

What is known stands under [Evidence](#evidence), what had to be assumed and the reason for it under
[Assumptions, and why](#assumptions-and-why), and every work that was used under [References](#references).

## Make the animal

Keep `mesozoic-labs` and `mesozoic-skins` in neighboring directories. Use the training repository's
[base installation](https://github.com/mesozoic-labs/mesozoic-labs#getting-started) to record a glide. Run this
from the root of **mesozoic-labs** with its environment active.

```bash
python -m environments.quetzalcoatlus_northropi.anatomical.audit --trace flight.npz
```

Then, from the root of **mesozoic-skins**, use the [Blender build environment](../../README.md#build-the-large-files)
with Python 3.13, bpy 5.2.6 and MuJoCo 3.10.0.

```bash
ANIMAL=quetzalcoatlus_northropi
OUT=build/$ANIMAL
TRACE=../mesozoic-labs/flight.npz
venv/bin/python $ANIMAL/sculpt/make.py $OUT --trace $TRACE
venv/bin/python $ANIMAL/sculpt/check.py $OUT/demo_skin --trace $TRACE
venv/bin/python $ANIMAL/sculpt/check.py $OUT/training_skin --trace $TRACE
```

Without `--trace` the animal moves each shoulder through its range. Both scripts accept `--model PATH` to read the
flight model's XML from another checkout. The model needs the `skins/` folder beside it.

For a quick preview use `--size 0.25` in a new build directory. The scripts protect an existing `animal.blend` unless you
pass `--rebuild`. With that flag a rebuild replaces generated files, so keep hand edits elsewhere. When changing the
motion or cameras alone, `--reuse-paint` skips the texture work. Repaint after changing the shape or the UVs.

| Output under `$OUT` | Use |
| --- | --- |
| `animal.blend` | Edit the sculpt or render using the packed images, sunlight and three tracking cameras |
| `adult.xml`, `motion.npz`, `demo_skin/` | Play back the display model in MuJoCo, with no contacts, gravity or motors |
| `training_skin/` | Same six meshes and weights with smaller PNGs, about 4.9 MB in all |
| `rig.npz` | Body frames and world poses for the Blender armature, relative to the model's starting position |
| `textures/`, `skin.npz` | Painted colors, relief, colors with relief shading for MuJoCo, and the relief ranges in meters |

### Watch or film

In Blender press F12 for a still. The **glide** camera looks down from the right. **wings** shows the outline from
above and **portrait** frames the face. Each camera follows the torso while the horizon stays level. To choose
another one, show the Stage collection and use View → Cameras → Set Active Object as Camera.

The active action, `range_of_motion`, lasts 49 frames. Markers identify each hinge. For the flight trace, use the
[Action Editor](../../README.md#render-an-animal-in-blender) to switch to `recorded_motion` and set the end frame to
97. The recording lasts four seconds at 24 frames per second with both endpoints included. It starts in flight,
travels about 95 m and descends about 6.4 m. The drop is an outcome of the simulation. The recording contains no
launch or landing.

The MuJoCo viewer needs only this repository and the generated display files. Use a Python environment with
`mujoco` and `numpy`. To write images or video, add `imageio` and `imageio-ffmpeg`. On macOS use `mjpython` to open
the window. On Linux without a display set `MUJOCO_GL=egl` for filming.

```bash
python $ANIMAL/view.py $OUT
python $ANIMAL/view.py $OUT --still --camera portrait --film $OUT/head.png
python $ANIMAL/view.py $OUT --still raised --camera wings --film $OUT/raised.png
python $ANIMAL/view.py $OUT --film $OUT/glide.mp4
```

The viewer resets to the starting pose after each run. The poses `spread`, `raised` and `lowered` show the wings at
rest and at ±0.20 radians of shoulder elevation.

### Update the flight example

Use a full-size build and check both packs first. The following replaces the six existing PNGs and six SKNs in the
training checkout. Keep the display model and its animation here.

```bash
DEST=../mesozoic-labs/environments/$ANIMAL/anatomical/assets/skins
cp "$OUT"/training_skin/*.skn "$OUT"/training_skin/*.png "$DEST"/
```

The example loads the meshes under their existing names. A change in the number of meshes, material properties or
filenames needs matching changes to its XML. Then repeat this from the training checkout:

```bash
python -m environments.quetzalcoatlus_northropi.anatomical.validate
```

The skin contributes no lift or inertia.

To check the static web model, follow [Export for the 3D viewer](../../README.md#export-for-the-3d-viewer), then run

```bash
venv/bin/python tools/export_web.py $OUT/animal.blend $OUT/$ANIMAL.glb
```

The file includes all 107,456 triangles and the relief-shaded colors in about 2.2 MB. It shows the rest pose. The
rigged playback uses the exported skin weights and the flight trace instead.

## Evidence

[adult.json](adult.json) records the dimensions, landmarks and sources in the neutral pose. The skin check compares
these values with the exported mesh, the reference rig and the curves in [form.py](form.py). After changing a
landmark, update the corresponding measurement and its basis in the same change.

The type specimen, TMM 41450-3 from Texas, preserves part of one wing. Much of what we know about the genus comes
from the smaller, separate species *Q. lawsoni*: Andres and Langston 2021. Witton and Habib 2010 summarize the giant's
wing measurements and compare flight models. The table holds what rests on their study. What was chosen for this build
is listed [further down](#assumptions-and-why).

| Feature | This model | Basis |
| --- | --- | --- |
| Span | 10.00 m | Lower end of the 10–11 m in Witton and Habib 2010. The data behind that estimate had not been published, they write, but one of them and other researchers had confirmed it, and it agrees with published wing proportions of the family |
| Shoulder to elbow | 0.540 m | They report a left humerus 544 mm long. Joint centers in this sculpt approximate that length |
| Shoulder height | Near the middle of the trunk | They describe it there |
| Fourth finger | Starts 2.744 m from the midline | It takes up 47% of the wing length, a number that they quote from Unwin et al. 2000. Table 3 of that study lists the wing bones of a smaller *Quetzalcoatlus*, TMM 42422: the finger makes up 1,102 of their 2,330 mm. Applied here to each 4.80 m projected shoulder-to-tip distance |

No external mesh, scan or photograph enters the build.

## Assumptions, and why

The type specimen keeps only part of one wing. Andres and Langston 2021 refer six more giant specimens to the species,
but nothing in this build is recorded as taken from them. So most of the animal is a reconstruction. What changes its
size or look most comes first.

| Assumed | Why | What would also fit |
| --- | --- | --- |
| **Size:** 10.00 m from wing tip to wing tip | A trial value at the low end of the 10 to 11 m in Witton and Habib 2010 | Up to 11 m |
| **Head and neck:** a long, toothless bill that reaches 3.95 m ahead of the shoulders, a narrow neck, a raised crest, the profile, the posture and the size of the eyes | The wing says nothing about them. The overall form draws on the genus. The profile, posture, eyes and crest of this individual are an artist's choices | Not worked out |
| **Colors and surface detail:** cream throat, blue-green back, amber eyes, striped crest, buff mottled membranes, their fine fibers and vessels | Neither the colors nor the fine pattern are known for this animal | Any other color |
| **Outline of the wings:** about 8.02 m² in plan view between shoulders and tips, with a forward bend at the knuckles and swept tips. The rear edge meets the leg a third of the way from knee to ankle, and no membrane joins the two legs | The fossil leaves the trailing edge and the attachment to the leg open. The outline is artistic. The flight experiment does not use it, but two idealized panels of 7.2 m² in all | A membrane that reaches the ankle, as Witton and Habib 2010 assume in one place. They list two earlier reconstructions with 9.55 and 11.36 m² |
| **Trunk:** about 1 m long from the hips to the start of the neck, 0.56 m wide and 0.57 m deep at the shoulders | No bone of it is used, and no reason for its size is recorded. The trunk of the flight rig is about as long and as wide | About 0.65 m for chest and belly together, as Witton and Habib 2010 expect for this species |
| **Coat:** fine strokes like filaments on head, neck and trunk | No reason is recorded | Not worked out |
| **Hind limbs:** trailing feet with four visible toes each, the length of the limbs and the spread of the toes | The wing of the type specimen says nothing about them. They are an artist's choices | Not worked out |
| **Shoulders, wrists and small fingers:** 0.40 m between the shoulders, the place and bend of the wrist, three small clawed fingers on each hand | The width comes from the flight rig. The wrist is a choice. For the small fingers no source is noted | Not worked out |
| **Pose and joints:** a glide with both wings stretched out and the legs trailing. Only the shoulders turn: the wings rise and sink by up to 20 degrees, their front edges by up to 17 | The flight rig has three stiff bodies, the trunk and the two wings. For the pose and the limits no reason is recorded | Not worked out |
| **Weight:** 200 kg in the flight experiment | A trial value in the range examined for giant pterosaurs. The painted surface has no effect on it | 180 to 250 kg, which Witton and Habib 2010 use for this species |

## References

| Cited as | Work |
| --- | --- |
| Andres and Langston 2021 | Andres B, Langston W. 2021. Morphology and taxonomy of *Quetzalcoatlus* Lawson 1975 (Pterodactyloidea: Azhdarchoidea). Journal of Vertebrate Paleontology 41(sup1):46-202. [10.1080/02724634.2021.1907587](https://doi.org/10.1080/02724634.2021.1907587). Only the abstract was read for this list |
| Flight rig | Mesozoic Labs. [Skeleton and wing panels of the flight experiment](https://github.com/mesozoic-labs/mesozoic-labs/blob/main/environments/quetzalcoatlus_northropi/anatomical/assets/quetzalcoatlus_northropi_anatomical.xml) and the [review of its anatomy and motion](https://github.com/mesozoic-labs/mesozoic-labs/blob/main/docs/reviews/QUETZALCOATLUS_GLIDE.md) |
| Unwin et al. 2000 | Unwin DM, Lü J, Bakhurina NN. 2000. On the systematic and stratigraphic significance of pterosaurs from the Lower Cretaceous Yixian Formation (Jehol Group) of Liaoning, China. Mitteilungen aus dem Museum für Naturkunde in Berlin, Geowissenschaftliche Reihe 3:181-206. [10.5194/fr-3-181-2000](https://doi.org/10.5194/fr-3-181-2000). Only its Table 3 was used |
| Witton and Habib 2010 | Witton MP, Habib MB. 2010. On the size and flight diversity of giant pterosaurs, the use of birds as pterosaur analogues and comments on pterosaur flightlessness. PLOS ONE 5:e13982. [10.1371/journal.pone.0013982](https://doi.org/10.1371/journal.pone.0013982) |

## Shape, paint and tests

- [form.py](form.py) lays out rings along the body, limbs and wings in meters. Each station controls thickness and
  position. A smooth curve joins the stations. Changing the leading or trailing edge in `OUTLINE` changes the
  projected membrane. Integrating the difference of those curves from 0.20 to 5.00 m and doubling gives the area
  named in the [assumptions](#assumptions-and-why). The membrane extends farther inward under the body to close the
  join.
- [paint.py](paint.py) works in millimeters at each pixel of the unwrapped skin. Long strokes follow the neck, fine
  ridges fan toward the trailing edge and shorter marks suggest vessels. The two sides share the same wing, limb
  and eye textures. Blender uses the relief as a bump map. MuJoCo and the static web export use shading baked
  into the color. The first two builds differed by one color level in a handful of pixels.
- [make.py](make.py) binds the meshes at the neutral pose. +X points forward, +Y left and +Z up. The rig has three
  bodies. Positive roll lifts the wing and positive pitch raises its leading edge. Between 0.20 and 0.65 m from
  the midline the skin blends between torso and wing. The elbow, wrist, fingers and legs have no independent motion.
- [check.py](check.py) loads each export onto the example in memory. It checks the span, UV coverage and rigid
  portions of the wings, then measures the change in triangle area around both shoulders. With the reference trace
  there are 162 poses, comprising 49 sweep frames, all 16 combinations of hinge limits and 97 glide samples.
  In this build triangle areas ranged from 0.58 to 1.96 times their rest area near the shoulders. The check flags
  ratios outside 0.30–3.00 to catch severe stretching or collapse. These are visual tolerances. The skin does
  not model tissue mechanics or test for every intersection between overlapping parts.
