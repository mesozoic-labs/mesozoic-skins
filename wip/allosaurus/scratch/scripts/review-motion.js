export const meta = {
  name: 'review-motion',
  description: 'Independent critics judge the joints, skin and movement of one animal: against the evidence, as an animation, as a rig; then one agent checks their findings',
  phases: [
    { title: 'Critique', detail: 'two or three critics who have not worked on the animal' },
    { title: 'Verify', detail: 'one agent tests every finding and orders what is true' },
  ],
}

const FINDINGS = {
  type: 'object',
  properties: {
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['must fix', 'should fix', 'polish'] },
          where: { type: 'string', description: 'part of the animal, with coordinates or the script and line when known' },
          problem: { type: 'string' },
          proof: { type: 'string', description: 'measurement with the evidence value, or the picture path and what is seen in it' },
          fix: { type: 'string', description: 'concrete: which way and how much' },
        },
        required: ['severity', 'where', 'problem', 'proof', 'fix'],
      },
    },
    good: { type: 'array', items: { type: 'string' }, description: 'what is right and must not be lost' },
    not_checked: { type: 'array', items: { type: 'string' } },
    pictures: { type: 'array', items: { type: 'string' } },
  },
  required: ['findings', 'good', 'not_checked', 'pictures'],
}
const VERIFIED = {
  type: 'object',
  properties: {
    confirmed: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['must fix', 'should fix', 'polish'] },
          where: { type: 'string' },
          problem: { type: 'string' },
          proof: { type: 'string' },
          fix: { type: 'string' },
        },
        required: ['severity', 'where', 'problem', 'proof', 'fix'],
      },
      description: 'true findings, duplicates merged, most important first',
    },
    rejected: { type: 'array', items: { type: 'object', properties: { finding: { type: 'string' }, why: { type: 'string' } }, required: ['finding', 'why'] } },
    missed: { type: 'array', items: { type: 'string' }, description: 'problems you saw that no critic named' },
    verdict: { type: 'string', description: 'three to six sentences: how close this movement and rig are to museum quality, and what matters most' },
    best_pictures: { type: 'array', items: { type: 'string' }, description: 'paths of the two to five pictures that show the state best' },
  },
  required: ['confirmed', 'rejected', 'missed', 'verdict', 'best_pictures'],
}

const { animal, folder, pack, evidence, brief, notes, critics } = args
const S = '/tmp/claude-0/s/175075497205/scratchpad'
const head = `You judge the joints, the skin weights and the movement of a sculpted, life-size ${animal} for the repository /home/user/mesozoic-skins. The owner asked for "Blender models of high quality that are evidence-based" with the T. rex already there as the reference point ` +
  `(tyrannosaurus_rex/ with adult.xml, walk.npz and demo_skin/ shows that standard). The animal's scripts are in ${folder} (sculpt/rigging.py, sculpt/gait.py or swim.py, sculpt/skeleton.py and the block "movement" of sculpt/adult.json belong to the rigger; a sculptor is still painting it, so judge neither color nor surface). ` +
  `The rigged animal to judge is ${pack}: adult.xml, demo_skin/ and the motion file, readable with ${S}/verify/skins.py. The checked evidence is in ${evidence} (BRIEF.md and evidence.json; evidence.json wins), the rigger's task in ${S}/sculpt/MOVEMENT.md and ${brief}.\n${notes || ''}\n\n` +
  `Rules: change nothing in the repository or in ${pack}; write only below ${S}/review/${args.key}_motion. Use ${S}/venv/bin/python (bpy 5.2, mujoco, numpy, scipy, pillow, imageio), NUMBA_NUM_THREADS=1, MUJOCO_GL=egl, nice -n 12, one job at a time; anything above 1.5 GB goes through ${S}/scripts/heavy.sh COMMAND. Keep single commands near a minute. ` +
  `${S}/verify/check_bend.py, check_gait.py and check_mujoco.py print figures and draw sheets, but they are the rigger's tools too: measure the most important things in your own way. You cannot watch a film, so make contact sheets of consecutive frames and look at every picture with the Read tool. ` +
  `Report only what you can prove, with a measurement or a picture that shows it, and say how to correct it. Do not praise for politeness, do not invent faults to fill a list, and say what is already right so that it is not lost.`

const PROMPTS = {
  biomechanics: 'You are the expert on how animals move. Compare the movement with the evidence, number by number: speed, stride or stroke, timing of each foot or fin, joint angles at the key moments, path of the body, track, limits of the joints. Measure all of them yourself from the motion file and the skin. ' +
    'Then ask whether the movement is physically possible: where must the ground or the water push, does the body speed up and slow down as it has to, do planted feet stay where they are, are the accelerations right for this mass, do the parts that hang behind follow late enough. ' +
    'Compare with films and studies of living relatives that the evidence names. Check that adult.json calls nothing measured or estimated that is chosen, and that every number of the movement has an honest basis.',
  animation: 'You are the animator. Judge whether this reads as a living animal of its size: weight, timing, arcs of feet, head and tail, overlap and delay, silhouettes at the key moments, small differences between the strides, quiet parts and accents. Make contact sheets of consecutive frames from the side, from ahead, from behind and from above, and close ones of feet, hands, head, shoulders, hips and tail, ' +
    'at least 200 frames in all. Look for jerks, mechanical repetition, sliding, floating, knees that pop, parts that pass through each other, stiffness, and movements that belong to another animal or to a toy. Look at the loop where its end meets its start. Name the five changes that would raise the quality most.',
  rig: 'You are the technical reviewer of the rig. Every joint at both limits and in the combinations that the movement uses: tearing, collapse, folds through folds, skin through skin, stretched texture, loose pieces, single vertices with wrong weights, feathers, horns, hooves, claws, suckers or eyes that bend although they are stiff. Look close, from both sides and from below, at least 150 pictures in all. ' +
    'Check left against right, weights that sum to one, names and order of the bodies, places of the joints against sculpt/skeleton.py and the evidence (they must not move), masses and centers against the evidence, limits with their reasons, the grouping of range_of_motion, the code (readable, no private paths, ruff check and ruff format clean), and that make.py builds the rig from the mesh of a fresh form step and not from vertex numbers.',
}

phase('Critique')
const critiques = (await parallel(critics.map(key => () =>
  agent(`${head}\n\n${PROMPTS[key]}`, { label: `${args.key}: ${key}`, phase: 'Critique', schema: FINDINGS }).then(r => ({ key, ...r }))))).filter(Boolean)
log(`${animal}: ${critiques.reduce((n, c) => n + c.findings.length, 0)} findings from ${critiques.length} of ${critics.length} critics`)
if (!critiques.length) return { failed: true }

const verified = await agent(`${head}\n\nIndependent critics wrote the findings below. You have not seen the animal before. Test every finding yourself: repeat the measurement or render the spot. Reject what is wrong, exaggerated, contradicted by evidence.json, or a matter of taste that would not make the animal better; ` +
  `merge duplicates; correct the size and direction of each fix; order the rest by how much they matter to a viewer and to a paleontologist or biologist. Add what they missed.\n\nFindings:\n${JSON.stringify(critiques.map(c => ({ critic: c.key, findings: c.findings, not_checked: c.not_checked })))}`,
  { label: `${args.key}: verify`, phase: 'Verify', schema: VERIFIED })
return { animal, verified, good: critiques.flatMap(c => c.good), not_checked: critiques.flatMap(c => c.not_checked), critiques }
