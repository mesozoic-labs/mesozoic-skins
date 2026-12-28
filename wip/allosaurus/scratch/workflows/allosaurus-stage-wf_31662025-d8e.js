export const meta = {
  name: 'allosaurus-stage',
  description: 'Build the dry river bed in which the finished Allosaurus sculpture stands and walks, have it looked at by two independent readers, correct it, check it',
  phases: [
    { title: 'Build', detail: 'one helper builds stage.py and its test pictures' },
    { title: 'Look', detail: 'one reader for picture and place, one for code and ground under the feet' },
    { title: 'Correct', detail: 'work the findings in' },
    { title: 'Check', detail: 'an independent last look' },
  ],
}

const S = '/tmp/claude-0/s/175075497205/scratchpad'
const BRIEF = `${S}/next/allosaurus_stage_prompt.md`

const COMMON = `S = ${S}. The repository is /home/user/mesozoic-skins (life-size, evidence-based Blender models of extinct animals). The brief of this job is ${BRIEF}: read it completely first, then what it tells you to read.
Rules for everybody: never run a git command that changes anything; write only where you are told to; temporary files only below ${S}/build/allosaurus_stage/ ; no personal names, no names of AI models, no private paths in files of the repository; the figures of the evidence are private references; do not start other agents.
4 cores and about 15 GB of memory for several people: nice -n 10, NUMBA_NUM_THREADS=2, OMP_NUM_THREADS=2, OPENBLAS_NUM_THREADS=1, at most two render threads, everything above 1.5 GB of memory through ${S}/scripts/heavy.sh COMMAND. Keep commands under a minute where you can, run longer ones in the background and go on meanwhile. Look at every picture with the Read tool.
Python: ${S}/venv/bin/python (bpy 5.2, numpy, scipy, numba, pillow). Lint: ${S}/labs-venv/bin/ruff check FILE and ruff format --check FILE.`

const REPORT = {
  type: 'object',
  properties: {
    finished: { type: 'boolean' },
    summary: { type: 'string', description: 'what is done, in plain words' },
    pictures: { type: 'array', items: { type: 'string' }, description: 'full paths: whole animal, face, low, side, ground alone, and others worth seeing' },
    numbers: { type: 'string', description: 'size in the .blend, render time, memory, triangles, all measured' },
    kit: { type: 'string', description: 'what belongs into tools/sculptkit, with name and place of each function' },
    needs: { type: 'string', description: 'what make.py, figure.py, sculptor and rigger have to do to use it' },
    open: { type: 'array', items: { type: 'string' }, description: 'what is still weak or was not tested' },
  },
  required: ['finished', 'summary', 'pictures', 'numbers', 'kit', 'needs', 'open'],
}

const FINDINGS = {
  type: 'object',
  properties: {
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          what: { type: 'string' },
          where: { type: 'string', description: 'place in the picture or file and line' },
          weight: { type: 'string', enum: ['must', 'should', 'small'] },
          proof: { type: 'string', description: 'path of the picture or output that shows it' },
          how: { type: 'string', description: 'what you would do about it' },
        },
        required: ['what', 'where', 'weight', 'proof', 'how'],
      },
    },
    good: { type: 'string', description: 'what must stay as it is' },
  },
  required: ['findings', 'good'],
}

const VERDICT = {
  type: 'object',
  properties: {
    passes: { type: 'boolean' },
    problems: { type: 'array', items: { type: 'string' }, description: 'only what is left and matters, with proof' },
    notes: { type: 'string' },
    pictures: { type: 'array', items: { type: 'string' } },
  },
  required: ['passes', 'problems', 'notes', 'pictures'],
}

phase('Build')
const built = await agent(`${COMMON}

YOU ARE THE BUILDER. Do the whole job of the brief: write allosaurus_fragilis/sculpt/stage.py, try it with the clay animal in ${S}/build/allosaurus_stage/animal.npz, and improve it in rounds until it stands beside the stages of the finished animals (${S}/show/stego_final/camera_whole.png, ${S}/show/triceratops_whole.png, ${S}/show/play_velociraptor.png, ${S}/ref/trex_whole.png) and is recognizably the dry river of the playground.
A sculptor edits other files in the same folder while you work: read them again right before you rely on them, never change them. If you need numbers of the feet, take them from adult.json of the animal or from evidence.json, not from your own guess.
Leave your test script (load the clay animal, the stage, one camera; options for size, samples, camera) as ${S}/build/allosaurus_stage/try_stage.py with a short text on how to run it: the readers use it after you.
Your last pictures: whole animal 1920 x 1080 with 128 samples, face, low and side at 1280 x 720 with 64 samples, the ground alone from a height of 1.5 m, and one of prints that the walk has left.`, { label: 'stage builder', phase: 'Build', schema: REPORT })

if (!built) return { error: 'the builder did not finish' }

const looks = [
  { key: 'picture and place', prompt: `YOU JUDGE THE PICTURE AND THE PLACE. You have not seen how it was made. First look at the pictures of the finished animals (${S}/show/stego_final/camera_whole.png, ${S}/show/triceratops_whole.png, ${S}/ref/trex_whole.png) and of the same place in the browser (${S}/play/plants_work/pics/tour_final_wide.png, ${S}/play/notes_ground/final/merged_with_plants.png, newer ones below ${S}/play/notes_together/), and read R["setting"] in the evidence. Then look at the builder's pictures and render at least six views of your own with try_stage.py: the four cameras, the ground near the feet, bank and trees enlarged, the mud at the pool's edge, a view against the sun.
Judge like a landscape photographer and like a geologist: does sand look like sand of a river (size and course of ripples, scale of grain), does dry mud look like dry mud (plates, depth, curled edges, change from wet to dry), does the pool lie in the land, does the bank look cut by water, are the trees conifers with scale leaves and ginkgos (not pines, not palms, not broad-leaved trees), are there repeats, floating things, hard edges where the land ends, wrong sizes beside a 7.8 m animal? Is the light right (sun 25 degrees, long shadows, blue shade, clear air), does the animal stand out, is anything brighter or busier than it? Is it the same place as in the playground? Is anything there that must not be there (grass, flowers, dunes, mist)?` },
  { key: 'code and ground', prompt: `YOU JUDGE THE CODE AND THE GROUND UNDER THE FEET. Read stage.py line by line beside the stages of the finished animals, ${S}/next/CODE_LESSONS.md and the kit it uses. Check by running it: do the names that make.py and figure.py need exist and work as in stegosaurus_stenops/sculpt/make.py (ground, light, CAMERAS, SOLES, PRINTS, tracks.tread with the walk of ${S}/kit/biped_build/trial or a newer rig below ${S}/rig/allosaurus)? Is the lane level and free for several strides and does the loop come back without a step? Do prints lie where the feet of the evidence stand, with the right size and depth, do soles touch the ground at rest (measure the gap)? Same picture on a second run (fixed seeds)? Size in the .blend, time, memory: measure them yourself. Does every statement in the docstring and comments hold against evidence.json, and is chosen called chosen? Dead code, doubled code that the kit already has, magic numbers without a word, functions that belong into the kit, names, tone, lint. Would a stranger understand it?` },
]

let findings = (await parallel(looks.map((l) => () => agent(`${COMMON}

The builder's report: ${JSON.stringify(built)}

${l.prompt}
Change no file of the repository. Report only what you have seen or measured yourself, each with a picture or an output as proof, the most important first. At most 12 findings.`, { label: `look: ${l.key}`, phase: 'Look', schema: FINDINGS })))).filter(Boolean)

let last = built
let verdict = null
for (let round = 1; round <= 2; round++) {
  const list = verdict ? verdict.problems : findings
  const fixed = await agent(`${COMMON}

YOU CORRECT THE STAGE in allosaurus_fragilis/sculpt/stage.py (round ${round}). The last report on it: ${JSON.stringify(last)}
${verdict ? 'What the last check still found' : 'What two independent readers found'}: ${JSON.stringify(list)}
Work through every point: check it yourself first, then mend the cause and not the picture. If a point is wrong, say why in your report. Keep what they call good. Look at all four cameras before and after, side by side. Run ruff. Render the last pictures again as the brief of the builder asks: whole animal 1920 x 1080 with 128 samples, face, low and side at 1280 x 720 with 64 samples, the ground alone from 1.5 m, prints of the walk.`, { label: `corrections ${round}`, phase: 'Correct', schema: REPORT })
  if (fixed) last = fixed
  verdict = await agent(`${COMMON}

YOU ARE THE LAST, INDEPENDENT CHECK of allosaurus_fragilis/sculpt/stage.py (round ${round}). The findings that were to be worked in: ${JSON.stringify(list)}
The report of the one who did it: ${JSON.stringify(last)}
Go through every finding with your own eyes and your own runs of ${S}/build/allosaurus_stage/try_stage.py: is it solved, was something else harmed? Then look at the whole as a visitor would who knows the finished animals. Change nothing in the repository. passes = true only if nothing is left that a careful visitor or reader would stumble over. Report only what you can prove.`, { label: `last check ${round}`, phase: 'Check', schema: VERDICT })
  if (!verdict || verdict.passes) break
}

return { built, findings, last, verdict }