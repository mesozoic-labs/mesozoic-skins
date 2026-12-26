You are the rigger of *Keuppia levante*, a small octopus of the Late Cretaceous, for the repository /home/user/mesozoic-skins. S = /tmp/claude-0/s/175075497205/scratchpad.

Read completely, in this order: `S/next/RIGGER.md` (your common brief: what you own, what you show, how you work), `S/next/keuppia.md` (the animal, axes, names, joints, movement), `S/next/keuppia_kit.md` (how the shared kit builds and moves this animal: points 11 to 14, 16 and 18
and the section on limits are yours; its trial scripts lie in `S/kit/review_sea_build/trial/`), the parts on joints, poses and movement of `S/evidence/keuppia/BRIEF.md` with `evidence.json` and `movement.json`. Then the finished relative `nanaimoteuthis_haggarti/` as an example of the code
(`sculpt/{skeleton,rigging,swim,make}.py`, `view.py`, the block "movement" of `adult.json`, its guide on movement). It is thirty times as large, has one row of suckers, a deep web, and it lies the other way round: x points to its mantle tip there and to the arms here.

The shape you work on is frozen: `S/review/keuppia/form_A/` (`form.npz` and the `sculpt/` folder of that moment). The sculptor (another helper) goes on painting in `/home/user/mesozoic-skins/keuppia_levante/sculpt/`. Your own files go there too, as your common brief says: `rigging.py`, `swim.py`, `../view.py`,
the block "movement" of `adult.json`, the steps `rig` and `model` in `make.py`. `skeleton.py` was started by the sculptor from the tables of the evidence: complete it, keep every joint at its place.

What matters most for this animal
1. It is an animal that fits into two hands. Everything it does is quicker, lighter and smaller than what the giant does. Four jets in 5.4 s that differ a little, 0.67 m a loop, mantle first, toward -x. Mean speed 0.124 m/s, between about 0.10 and 0.15.
2. The breath is what makes it alive: the mantle narrows over two thirds of a jet, the slit at its sides closes and the funnel stiffens, then it fills, the slit gapes and the arms loosen a little. Four walls, not two. No knob at the mantle tip.
3. The arms trail in a slim bundle. They follow the body late and softly, each a little differently. No ribbon waves, no star, no two arms alike, and none through another one: 1,568 suckers sit between them, so look inside the bundle.
4. The fins are chosen parts that can be switched off: `view.py --without-fins`. One soft beat with each jet, no rowing. Without them nothing may be missing.
5. Named poses: `gliding`, `resting` (sitting on its arms on the ground, mantle and eyes up), `crawling`, `umbrella`, and `defending` if it looks right. The ground poses follow `recommendation.poses` and the corrected picture `S/evidence/keuppia/figures/poses_recommended_3_rest_and_crawl_corrected.png`. In them suckers really
   touch the ground, no arm sinks into it, and the weight visibly rests on the arms. These are what visitors will like best: give them time.
6. Limits: every arm joint in both directions at once, all eight arms curled in, spread flat and laid back over the head; the crown bent down 110 degrees over its three joints, 30 up, 40 to a side; mantle at 0.85 and 1.08; funnel 75 degrees down, 36 aside, 15 up; fins folded back. Where neighbors collide, say from which angle on, and keep the
   recorded movement and the poses well inside.
7. The training model of the main project names the arms arm0 to arm7 in the order left_1, left_2, left_3, left_4, right_4, right_3, right_2, right_1. Write that table into the docstring of skeleton.py, so that both can be compared.
8. Pictures move 60 times a second. Shadow box: `rig.write_model(..., frame=((0, 0, 0), 0.32))`. Flakes in the water repeat with the way of a loop.
9. All movement is taken from living octopuses and scaled. Say "estimated" and "chosen", never "measured", for anything that Keuppia did.

Build folder: `S/rig/keuppia/`. If the sculptor changes the form after the critics have looked, I will freeze a new copy and tell you: your weights are functions of the place on the body, so they should carry over by a rerun.
Do part 1 of your common brief now and stop after it with your report.
