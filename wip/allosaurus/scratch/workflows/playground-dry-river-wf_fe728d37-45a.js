export const meta = {
  name: 'playground-dry-river',
  description: 'Build the dry river landscape that Allosaurus walks through in the playground: ground, plants, joining both, three independent reviews, corrections, final check',
  phases: [
    { title: 'Build', detail: 'ground and plants side by side' },
    { title: 'Join', detail: 'one landscape, light and air, all checks' },
    { title: 'Review', detail: 'evidence and words, look, code' },
    { title: 'Correct', detail: 'work the findings in' },
    { title: 'Check', detail: 'a fresh eye on the result' },
  ],
}

const S = '/tmp/claude-0/s/175075497205/scratchpad'
const START = `Read ${S}/play/PLACE.md first, the whole file: it is the common brief, with the reasons, the paths, the limits and the traps. Then read the files that it names.
Your final answer is data for the lead, not a message to a person. Say plainly what you did not manage or did not check.
Run your own commands with nice -n 12: a sculptor works on the same machine and comes first. Never wait with sleep for longer than a minute at a time.`

const BUILT = {
  type: 'object',
  required: ['commit', 'summary', 'numbers', 'pictures', 'open'],
  properties: {
    commit: { type: 'string', description: 'full id of your last commit in your own copy' },
    summary: { type: 'string', description: 'what is there now and how it is built, at most 25 lines' },
    numbers: { type: 'string', description: 'sizes of files in bytes, triangles and calls in the first view, times, proof that the old places are unchanged' },
    pictures: { type: 'array', items: { type: 'string' }, description: 'absolute paths of the pictures that show it best' },
    open: { type: 'array', items: { type: 'string' }, description: 'what is missing, weak or not checked' },
  },
}
const FOUND = {
  type: 'object',
  required: ['verdict', 'findings', 'checked'],
  properties: {
    verdict: { type: 'string', description: 'two or three sentences' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        required: ['weight', 'what', 'proof', 'proposal'],
        properties: {
          weight: { type: 'string', enum: ['must', 'should', 'could'] },
          what: { type: 'string' },
          proof: { type: 'string', description: 'file and line, picture path with place, or number' },
          proposal: { type: 'string' },
        },
      },
    },
    checked: { type: 'string', description: 'what you looked at and what you could not check' },
  },
}
const DONE = {
  type: 'object',
  required: ['ready', 'verdict', 'findings', 'numbers', 'pictures', 'commit'],
  properties: {
    ready: { type: 'boolean', description: 'true only if nothing that must be mended is left' },
    verdict: { type: 'string' },
    findings: FOUND.properties.findings,
    numbers: { type: 'string' },
    pictures: { type: 'array', items: { type: 'string' } },
    commit: { type: 'string' },
  },
}

phase('Build')
const [ground, plants] = await parallel([
  () => agent(`${START}

YOUR PART: the ground, the light and the air. Your copy: ${S}/play/ground (server port 5181). Another agent makes the plants at the same time in ${S}/play/plants; don't touch that one.

1. FIRST, within your first half hour: tools/dry_river/land.py. It gives heights() for the whole square of 160 m (lane, pools, old channels, bars, banks, plain above the banks), how far the water is,
   where the banks and the plain are, WATER, LOW, HIGH, SIZE, FOLDER, noise() and step(), in the manner of tools/floodplain/land.py. Copy it to ${S}/play/LAND/land.py with a picture of the land from above
   (heights, water, banks, lane, seen area) and then write ${S}/play/LAND/READY with one paragraph: which functions there are, what they return, where trees, horsetails and ferns should stand. The plants agent waits for it.
   If you change the land later, copy it again and add a dated line to READY.
2. The ground pictures: a tile of rippled sand, a tile of cracked mud for the zone round the water, and pebbles in bars, with the script or scripts that make them (tools/dry_river/), and places/dry_river/ with place.json, land.webp and the pictures.
3. What src/ground.ts and src/places.ts need for it, as optional entries: the second soil near the water, pebbles without standing leaves, the color of steep banks, fine height steps. The old places must stay exactly as they are, pixel for pixel, and must not load or bake more.
4. Light and air of a clear dry late afternoon (place.json). If the air needs an optional number, add it with today's behavior as default.
5. Look at it again and again with the stand-ins: first view in a wide (1280x720) and an upright window (390x844), from near (zoom=3, prints in sand and in mud), from above (pitch=40), from the other side (yaw=180), and at walked = 0, 20, 40 ... 140.
   Compare with the pictures of the floodplain and the dunes in ${S}/play/base/pics. Go on until it is as good as they are. No plants are needed for that: a place without plants.bin has none.
6. Commit in your copy, in sensible steps.`, { label: 'ground, light and air', phase: 'Build', schema: BUILT }),
  () => agent(`${START}

YOUR PART: the plants and the dead wood. Your copy: ${S}/play/plants (server port 5182). Another agent makes the land, the ground, the light and the air at the same time in ${S}/play/ground; don't touch that one.

1. tools/floodplain/plants.py and leaves.py hold a whole kit: the sheet of pictures, pieces, tubes, cards, folded leaves, forks, crowns, ferns, logs, sticks, the shade on the land, the packed file. Move what both places need into modules that both can import,
   with the land, the water, the light and the folder handed in instead of imported. Prove that the floodplain's scripts still write byte for byte what they wrote before the move (run them before and after on this machine, into a folder of your own:
   nothing in places/floodplain may change). Take over what is there instead of writing it a second time.
2. The forms for the dry river, in tools/dry_river/: horsetails (green at the water; straw colored, bent and broken elsewhere), conifers with scale leaves in several shapes and ages with open crowns, ginkgos that turn yellow with fan-shaped leaves,
   dry brown ferns, cycads or bennettites with stiff leaves on short trunks, bleached driftwood, and if time allows half buried bones. Each form has its pieces for near and far, as the floodplain's have. The sculptures' kit has simple forms of horsetails, cycads and
   conifers that were checked before: /home/user/mesozoic-skins/tools/sculptkit/plants.py and stegosaurus_stenops/sculpt/stage.py (read only). The leaves have to look like those of the real groups: overlapping scale leaves on ropy shoots, not needles of a pine;
   fans with a slit in the middle for the ginkgo; ribs, joints and small sheaths for the horsetail.
   To see a form before the land is there: put it on flat ground in a trial place of your own copy.
3. When ${S}/play/LAND/READY exists (look for it now and then; it should be there after about half an hour), take ${S}/play/LAND/land.py into your copy as tools/dry_river/land.py without changing it, and write where everything stands (standing()). Look at the file's date again before you finish: it may be newer.
   Horsetails at the pools and in old channels, trees in a loose line on the banks with gaps through which one sees sky, ferns in the shade of the bank and under trees, cycads few, driftwood on bars. Nothing on the lane or in deep water, and nothing that hides the animal or
   the robot in the first view: between them and the place where visitors stand at first, nothing higher than about 0.4 m close to the line of sight.
   The background of the first view (z above +30, x about -30 to 30) counts most: trees of different height and kind against the sky, not a hedge.
4. src/plants.ts was tuned for a misty forest (crowns turn into gray shapes, everything ends at 72 m). What clear air needs, add as optional entries of the place, with today's behavior as default: the floodplain must stay exactly as it is, pixel for pixel.
5. Look at everything with the stand-ins in your copy, near and far, wide (1280x720) and upright (390x844), from above, from behind, and at walked = 0, 20, 40 ... 140. For the ground take what the other agent has by then (copy their places/dry_river and their changes of src/ into a scratch copy, not into your commit).
6. Commit in your copy, in sensible steps.`, { label: 'plants and dead wood', phase: 'Build', schema: BUILT }),
])
log(`Ground: ${ground ? ground.commit.slice(0, 8) : 'missing'}. Plants: ${plants ? plants.commit.slice(0, 8) : 'missing'}.`)

phase('Join')
const joined = await agent(`${START}

YOUR PART: make one landscape out of two halves, and make it good. Your copy: ${S}/play/together (server port 5183). Make it with: git -C /home/user/playground worktree add --detach ${S}/play/together main ; cp -al /home/user/playground/node_modules ${S}/play/together/node_modules ;
then take over the commits of ${S}/play/ground and ${S}/play/plants (cherry-pick, both are worktrees of the same clone) and the stand-ins trial_rex and trial_stego from ${S}/play/ground/walkers.

What the two builders report:
GROUND: ${JSON.stringify(ground)}
PLANTS: ${JSON.stringify(plants)}

1. Join them. If the land has changed since the plants were set, run the plants' script again, so that everything stands on the ground.
2. Look at the whole with a painter's eye, with trial_rex, in five windows (1920x1080, 1280x720, 1024x768, 768x1024, 390x844), all round, from above, from near, and along the whole 160 m. The animal is the main thing: it must stand out from the sand, its lit flank and its reflection have to show,
   the background must be deep and calm. Tune light, air, colors, where things stand. Compare with ${S}/play/base/pics. Mend what looks cheap: hard seams, floating plants, terraces, repeating patterns, flat gray trees, plants that pop in, a hard line where the bed ends, puddles with ragged edges.
3. Is the first view free for the animal and the robot, and can one read the words on the page on it (white or dark words: src/places.ts, "dark"; src/page.css)? Measure the contrast of the words against the picture behind them in the five windows at walked = 0, 40, 80, 120: at least 4.5 to 1 for small letters.
4. Run everything: the old places are the same pixel for pixel (pictures before and after for all five old animals), npm run build, npm run test:browser. The checks list every folder in walkers/, so run them in a clean copy without the stand-ins, or move these out for that time.
   Sizes, triangles, calls and the time to prepare against the floodplain.
5. README.md: the new place in the table of places with its scripts, what the new entries do, and one sentence for "What is known, and what is a choice" only if something has to be said there. Keep it as short as the rest.
6. Commit. Leave the history tidy: a few commits with clear messages, no trial files.`, { label: 'one landscape', phase: 'Join', schema: BUILT })
log(`Joined: ${joined ? joined.commit.slice(0, 8) : 'missing'}`)

phase('Review')
const about = `The landscape lies in ${S}/play/together (a git worktree, last commit ${joined?.commit}). Judge it as it is there. Don't change anything in it: make your own copy for trials (git -C /home/user/playground worktree add --detach ${S}/play/NAME ${joined?.commit} ; cp -al /home/user/playground/node_modules ${S}/play/NAME/node_modules ; stand-ins from ${S}/play/together/walkers/trial_*), and keep your pictures there.
The builder reports: ${JSON.stringify(joined)}
Don't take the report for granted. Give each finding a weight: must (wrong, broken, or clearly worse than the old places), should, could. Only findings that you have proved. Look at your pictures yourself before you write about them.`
const reviews = await parallel([
  () => agent(`${START}

YOUR PART: a paleobotanist and sedimentologist who checks whether the landscape is true to what is known, and an editor of plain English. NAME is review_true, server port 5184.
${about}
Check against ${S}/evidence/allosaurus/evidence.json (recommendation.setting) and what you know about the Morrison Formation. Measure: the size of ripples, cracks, pebbles, banks and every kind of plant (from the scripts and from plants.bin), not only their names. Do the leaves and forms fit the groups they stand for (Cheirolepidiaceae, Ginkgoales, Equisetum, ferns, Bennettitales or cycads)? Is anything there that must not be: grass, flowers, broad leaves, palms, plants that look like them? Would a specialist call something wrong at first sight?
Do the heads of the scripts, the comments and README.md say honestly what is known and what is chosen, in plain, short, correct English that an outsider understands? Are names, numbers and sources right?`, { label: 'true and well said', phase: 'Review', schema: FOUND }),
  () => agent(`${START}

YOUR PART: an art director who sees it for the first time, and a visitor on a phone. NAME is review_look, server port 5185.
${about}
Take pictures in five windows (1920x1080, 1280x720, 1024x768, 768x1024, 390x844) of the first view, all round (yaw in steps of 45), from above (pitch 20 and 45), near (zoom 2 and 4), far (zoom .6), and at walked = 0 to 150 in steps of 10; also two pictures a few centimetres apart to find what flickers or pops. Open the page itself as visitors do (npm run build, then the built page with its words), and measure the contrast of its words in those windows.
Compare with the floodplain and the dunes. Is it as good? What looks like a cheap game: seams, terraces, repeats, floating or cut plants, gray trees, wrong shadows or reflections, a hard horizon, the same plant twice side by side? Does the animal stand out? Is the way of the animal and the robot free? Name the three changes that would improve it most.`, { label: 'the look', phase: 'Review', schema: FOUND }),
  () => agent(`${START}

YOUR PART: a senior engineer for three.js and WebGL who has to keep this repository healthy. NAME is review_code, server port 5186.
${about}
Read the whole change against main (git diff 706c07f..HEAD). Prove or disprove: the four old places and five old animals are the same pixel for pixel and file for file; the old scripts still write the same bytes; the new scripts write the committed files again when run a second time; no more is loaded or baked for the old places; nothing leaks when one switches between animals twenty times (renderer.info.memory); phones get smaller pictures; the shaders compile without warnings and without costly branches; it works with "plain" quality, reduced motion and a lost graphics chip.
Run all checks (npm run build, npm run test:browser) in a clean copy without the stand-ins. Are the new entries of place.json documented and checked by tests/files.test.mjs like the others? Is there code twice, code that is never used, or a knob that nobody needs? Is it as easy as before to add the next place? Sizes, triangles, calls, and the time to prepare the view against the floodplain.`, { label: 'the code', phase: 'Review', schema: FOUND }),
])
const all = reviews.filter(Boolean)
log(`${all.reduce((sum, { findings }) => sum + findings.length, 0)} findings, ${all.reduce((sum, { findings }) => sum + findings.filter(({ weight }) => weight === 'must').length, 0)} of them must be mended`)

let result = null, left = all.map(({ verdict, findings }) => ({ verdict, findings }))
for (let round = 1; round <= 2; round++) {
  phase('Correct')
  const mended = await agent(`${START}

YOUR PART: work the reviewers' findings into the landscape (round ${round}). Your copy: ${S}/play/together (server port 5183), where it was made; go on from its last commit.
FINDINGS: ${JSON.stringify(left)}
Check each finding yourself first. Mend every "must" and every "should" that you can confirm, and the "could" ones that are quick and clearly better. Where you disagree, say why with proof instead of mending it. After every change of the look, take the same pictures again and compare. Afterwards prove again that the old places are the same pixel for pixel, and run npm run build and npm run test:browser in a clean copy without the stand-ins. Commit in sensible steps.
In your summary list every finding with what became of it.`, { label: `corrections, round ${round}`, phase: 'Correct', schema: BUILT })

  phase('Check')
  result = await agent(`${START}

YOUR PART: the last check by somebody who has not worked on it (round ${round}). The landscape lies in ${S}/play/together (last commit ${mended?.commit}). Don't change it; make your own copy for trials: git -C /home/user/playground worktree add --detach ${S}/play/check_${round} ${mended?.commit} ; cp -al /home/user/playground/node_modules ${S}/play/check_${round}/node_modules ; stand-ins from ${S}/play/together/walkers/trial_*. Server port 5187.
What was found before: ${JSON.stringify(left)}
What the corrector says: ${JSON.stringify(mended)}
Verify that each finding is really mended or rightly refused, by looking and measuring, not by reading the report. Then look at the whole once more as a visitor would: first view in five windows (1920x1080, 1280x720, 1024x768, 768x1024, 390x844), a slow turn all round, the whole way of 160 m, near and from above, next to ${S}/play/base/pics. Run npm run build and npm run test:browser in the copy without stand-ins. Are the old places the same pixel for pixel? Is there any private data, trial file or name of a person or an AI model in the change?
ready is true only if you would publish it as it is.`, { label: `last check, round ${round}`, phase: 'Check', schema: DONE })
  if (!result || result.ready) break
  left = [{ verdict: result.verdict, findings: result.findings }]
}
return { ground, plants, joined, reviews: all, result }