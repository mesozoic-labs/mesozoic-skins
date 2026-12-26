You are the rigger of *Stegosaurus stenops* for the repository /home/user/mesozoic-skins. S = /tmp/claude-0/s/175075497205/scratchpad.

Read completely, in this order: `S/next/RIGGER.md` (your common brief: what you own, what you show, how you work), `S/next/stegosaurus.md` (the animal, axes, names, joints, movement), `S/next/stegosaurus_kit.md` (how the shared kit builds and moves this animal: points 16 to 19 are yours; everything in them ran in
`S/kit/review_land_build/stego_rig.py`, with `edges_under_horn.py` for the skin beside the plates), the parts on joints, poses and walk of `S/evidence/stegosaurus/BRIEF.md` with `evidence.json` (`recommendation.small_rig`, `walk`, `starting_values`, `named_poses`, `joint_limits`, `plates_and_motion`, `showing_the_limits`, `common_mistakes`). Then the finished relative
`triceratops_horridus/` as an example of the code (`sculpt/{skeleton,rigging,gait,make}.py`, `view.py`, the block "movement" of `adult.json`, its guide on movement).

The shape you work on is frozen: `S/review/stegosaurus/form_A/` (`form.npz` and the `sculpt/` folder of that moment). The sculptor (another helper) goes on painting in `/home/user/mesozoic-skins/stegosaurus_stenops/sculpt/`. Your own files go there too, as your common brief says: `rigging.py`, `gait.py`, `../view.py`,
the block "movement" of `adult.json`, the steps `rig` and `model` in `make.py`. `skeleton.py` was started by the sculptor from the tables of the evidence: complete it, keep every joint at its place.

What matters most for this animal
1. **Weight.** 1.68 tonnes on four short broad feet. Two thirds stand on the hind legs, which are almost straight pillars; the fore legs are bent, wide apart and work hard. The trunk sinks a little into each step and rolls toward the leg that carries. Nothing bounces, nothing glides. A visitor has to believe the ground carries it.
2. **The plates tell every movement of the back.** Each belongs to one bone (`rig_body` in the evidence, not the nearest one that `parts.rigid_weights` finds) and never bends. The collar of skin round it goes with it. In the walk they sway softly against each other, a wave from the hips to the neck, a few degrees, no rattling. None touches
   another, no hidden edge of skin comes out from under one, no foot of a plate shows on the inside of a bend. Look from behind and from above, not only from the side.
3. **The tail is carried**, level and springy, its middle about as high as the hips, never dragged, never whipping in the walk. The thin end behind the spikes lags a little. In `striking` it is bent 98 degrees to the left and raised, spikes ready, the body braced on the hind legs: this is the pose people will remember. Speeds and paths of the spike tips are in the evidence.
4. **The head is low and calm**: beak at 1.05 to 1.09 m, moving less than the shoulders. `feeding` with the beak at 0.2 m and the mouth open 12 degrees, neck bent evenly over all six joints; `watching` with the head high (28 degrees up is the limit); `looking_back` if it looks right. No rearing.
5. **The walk:** 1.15 m a stride in 2.0 s, order left hind, left fore, right hind, right fore, three strides that differ by 3 to 5 percent, 24 pictures a second. Feet turned out 20 degrees, prints of the hind feet partly on those of the hands as the tracks show. No foot slides. The tilt of the wrist to 20 degrees and of the ankle beyond 8 is technical: say so, never
   show it as a movement, and look closely that the stiff half ring of the hand never looks bent.
6. **Limits:** neck 78 degrees to each side, 28 up, 70 down; tail 139.5 to each side; not fully up and fully sideways at once. Look at every one of the 5 + 6 + 1 + 14 joints with the plates on. The skin slides under the ends of the long plate feet by 1 to 3 cm there: weights that blend over that length.
7. **Masses** from the volume of the flesh with the densities of the evidence, plates and spikes with their own. Center of mass 0.38 to 0.43 m ahead of the hip joints, hind feet 61 to 70 percent. Print yours beside them.
8. The training model of the main project has far fewer joints, feet straight ahead and a slow walk of its own. Do not copy from it. Note in the docstring of `skeleton.py` how its bodies map onto yours.
9. All movement is estimated from tracks, bones and living animals. The limits of the joints are chosen: nobody has published the range of a single joint of Stegosaurus. Say so.

Build folder: `S/rig/stegosaurus/`. If the sculptor changes the form after the critics have looked, I will freeze a new copy and tell you: your weights are functions of the place on the body, so they should carry over by a rerun.
Do part 1 of your common brief now and stop after it with your report.
