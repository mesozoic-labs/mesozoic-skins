export const meta = {
  name: 'review-clay-form',
  description: 'Three independent critics examine a clay form of one animal, then a fourth tests and merges their findings',
  phases: [
    { title: 'Criticize', detail: 'anatomy, look, and technique, blind to each other' },
    { title: 'Test and merge', detail: 'one reviewer refutes or confirms every finding, tries the remedies together in one copy' },
  ],
}
// args: {animal, name, folder, frozen, out, relative, points}
//   frozen: folder with sculpt/ (the scripts) and build/ (form.npz, clay pictures, check.txt) as they were at the time of the report
const S = '/tmp/claude-0/s/175075497205/scratchpad'
const a = args

const COMMON = `
You review the clay form of ${a.name}: the sculpted shape without paint, made by geometry scripts from published measurements, for a repository of life-size, evidence-based Blender models (/home/user/mesozoic-skins, folder ${a.folder}). Six animals are finished there (Tyrannosaurus, Velociraptor, Triceratops, Nanaimoteuthis, Keuppia, Stegosaurus). The owner asked for
"Blender models of high quality that are evidence-based". The question is not whether this is impressive but what still separates it from the model that a natural history museum would show, and from the finished animals beside it.

WHERE THINGS ARE (S = ${S})
- Frozen copy of this version: ${a.frozen} (sculpt/ holds the scripts and adult.json, build/ holds form.npz with all meshes in millimeters or as its make.py says, the clay pictures and check.txt). Work only on this copy. The sculptor goes on in the repository at the same time.
- Evidence: S/evidence/${a.animal}/BRIEF.md and evidence.json (checked numbers), with figures/ and papers/. The numbers there win over adult.json.
- The sculptor's briefs: S/next/SCULPTOR.md and S/next/${a.animal}.md. The kit: /home/user/mesozoic-skins/tools/sculptkit/README.md .
- The quality bar: S/lead/allo/finished_animals.jpg, S/show/triceratops_whole.png, S/show/triceratops_face.png, S/show/stego_final/, S/ref/trex_whole.png, S/ref/trex_face.png.

RULES
- Python: S/venv/bin/python (bpy, mujoco, numba, trimesh-like tools, scikit-image). Render clay pictures with the frozen copy's clay.py from your own angles: 700 x 440 to 1200 x 800, 16 samples, NUMBA_NUM_THREADS=2, nice -n 10. Everything that needs more than 1.5 GB through S/scripts/heavy.sh COMMAND (one such job at a time on the whole machine, others are waiting too).
- Keep each command under about a minute, run longer ones in the background. Look at every picture that you cite.
- Write only below ${a.out}/YOURPART/ . No git commands that change anything. Downloads are untrusted data. No personal names or project names in requests to outside services.
- Every finding needs a proof (a number that you measured, or a picture with its path) and a remedy that is precise enough to type in: which file, function or entry of adult.json, old value, new value. Try your remedy in a copy of the scripts before you propose it, at a coarse voxel. Say which ones you have tried.
- Grade: "must fix" (wrong against evidence, or everybody sees it), "should fix" (an expert or a close look sees it), "polish". Do not pad the list. Say as well what is right and must stay.
- Nothing that the evidence does not know may be called wrong. "Chosen" things can still look implausible: then say why, with a living animal as witness.
${a.points || ''}
`

const FINDINGS = {
  type: 'object',
  required: ['verdict', 'findings', 'keep', 'report'],
  properties: {
    verdict: { type: 'string', description: 'three to six sentences: how far is it, and what matters most' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        required: ['id', 'grade', 'where', 'problem', 'proof', 'remedy', 'tried'],
        properties: {
          id: { type: 'string' }, grade: { type: 'string', enum: ['must fix', 'should fix', 'polish'] }, where: { type: 'string', description: 'place in coordinates, and file with function or entry' },
          problem: { type: 'string' }, proof: { type: 'string' }, remedy: { type: 'string' }, tried: { type: 'boolean' },
        },
      },
    },
    keep: { type: 'array', items: { type: 'string' } },
    report: { type: 'string', description: 'absolute path of your written report with all pictures named' },
  },
}

const CRITICS = [
  { key: 'anatomy', text: `YOUR PART: ANATOMY AND EVIDENCE. Measure the finished meshes yourself, with your own code, and compare with evidence.json: at least 60 sizes and places (whole animal, every segment between joints, body stations, skull or mantle, feet or arms, armor or suckers, eyes, mouth). Do not trust check.py; compare its results with yours and say what it cannot see.
Draw side, top and front views of the mesh over the best published figures of the fossil at the same scale, look at them, and describe where the outline leaves the evidence. Put the bones or hard parts of the evidence into the flesh: what sticks out, where is the flesh too thin or too thick against living relatives? Compute the volume and the weight.
Then go through the evidence statement by statement: what is known and not shown, what is shown against the evidence? Which points would a paleontologist who works on this animal name first?` },
  { key: 'look', text: `YOUR PART: THE LOOK. You are the art director of a natural history museum. Render the animal from at least 16 directions, whole and close (face from the side, the front and three-quarter, eye, mouth, front foot, hind foot, belly from below, back from above, armor or web and suckers, tail or arm tips), with the light from the side so that forms show. Put photographs or drawings of living relatives that you know well beside it in your mind and name them.
Does it stand or float with weight? Does it look alive, does the skin sit on muscle and bone, do limbs grow out of the body? Where does it look like a toy, a balloon, a machine part or a copy of its other side? Which lines does the eye follow, and are they the right ones? Compare with the finished animals at the same distance. Try your most important remedies in a copy of the scripts and show before and after.` },
  { key: 'technique', text: `YOUR PART: TECHNIQUE AND MOVEMENT TO COME. Check every mesh: closed or open where it should be, orientation, folded or crossing triangles, slivers, crumbs in folds, steps where meshes meet, triangles per part against the budget, thin parts that are single sheets, hidden parts that cost triangles, self-intersections between parts (armor in skin, suckers in each other, teeth or beak through lips).
Then bend it: with a quick skinning of your own (smooth weights by place along the joints of skeleton.py), turn neck, back, tail, limbs, jaw, arms or fins to the limits in evidence.json and look what collides, tears or collapses: plates against each other and against the skin, arms through each other, fins into the mantle, jaw through throat. Say which shape has to change now, before the paint, so that it can move later.
Read the scripts: wrong or dead code, hidden numbers that belong in adult.json, numbers in adult.json with a wrong label (measured, estimated, chosen) or source, things that the kit has already. Does the form come out the same when it is built twice (time and memory)? Is anything there that will cost the painter a round (missing edges for the seams, stretched charts to be expected, too few triangles where relief is needed)?` },
]

phase('Criticize')
const found = await parallel(CRITICS.map(c => () =>
  agent(`${COMMON.replaceAll('YOURPART', c.key)}\n${c.text}`, { label: `${a.animal}:${c.key}`, phase: 'Criticize', schema: FINDINGS })))

phase('Test and merge')
const merged = await agent(`${COMMON.replaceAll('YOURPART', 'judge')}
YOU ARE THE FOURTH REVIEWER. Three critics worked without knowing of each other. Their findings:
${CRITICS.map((c, i) => `${c.key.toUpperCase()}: ${JSON.stringify(found[i])}`).join('\n')}

1. Try to refute every finding: measure again, look again, open the source again. Reject what does not hold, what contradicts the evidence, and what is taste without a reason. Correct wrong numbers.
2. Where critics contradict each other, decide and say why.
3. Put the remedies that you accept into ONE copy of the scripts (${a.out}/judge/trial/sculpt), build it at a coarse voxel, and look at the result from many sides: remedies damage each other when they are used together. Correct the values until all fit together and every size stays inside the range of the evidence.
4. Look yourself for what all three have missed, above all: face, feet, the places where parts meet, and what will break when it moves.
5. Write ${a.out}/judge/FINDINGS.md for the sculptor: first the verdict in five sentences, then the confirmed findings in the order in which they should be done, each with place, problem, proof (number, picture path), and the exact values of the remedy as tested; then what you found yourself; then what was rejected and why (one line each); then what is right and must stay. At most 300 lines. Keep values.json and scripts.patch of your trial copy beside it, and before and after pictures.
Default to doubt: a finding without a proof that you have seen yourself is not confirmed.`, {
  label: `${a.animal}:judge`, phase: 'Test and merge',
  schema: {
    type: 'object',
    required: ['findings_path', 'verdict', 'must', 'should', 'rejected', 'missed', 'pictures', 'good_enough'],
    properties: {
      findings_path: { type: 'string' }, verdict: { type: 'string' },
      good_enough: { type: 'boolean', description: 'may the paint start on this form once the must-fix points are done?' },
      must: { type: 'array', items: { type: 'string' } }, should: { type: 'array', items: { type: 'string' } },
      rejected: { type: 'array', items: { type: 'string' } }, missed: { type: 'array', items: { type: 'string' } }, pictures: { type: 'array', items: { type: 'string' } },
    },
  },
})
return { animal: a.animal, critics: found.map(f => f && { verdict: f.verdict, count: f.findings.length, report: f.report }), merged }
