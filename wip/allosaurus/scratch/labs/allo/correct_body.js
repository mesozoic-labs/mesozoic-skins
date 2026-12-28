export const meta = {
  name: 'correct-allosaurus-body',
  description: 'Rebuild the Allosaurus training model to the checked proportions: skeleton, skin, settings, tests, independent reviews, corrections, final check',
  phases: [
    { title: 'Build', detail: 'stage agents, one group after the other' },
    { title: 'Review', detail: 'independent reviewers' },
    { title: 'Fix', detail: 'verify and correct the findings' },
    { title: 'Check', detail: 'independent rerun of everything' },
  ],
}

const REPORT = {
  type: 'object',
  properties: {
    finished: { type: 'boolean', description: 'true only if the whole stage is done, its checks pass and it is committed' },
    summary: { type: 'string', description: 'what changed and why, with the files' },
    commits: { type: 'array', items: { type: 'string' } },
    measured: { type: 'string', description: 'old and new values side by side, each from a run' },
    checks: { type: 'array', items: { type: 'object', properties: { command: { type: 'string' }, result: { type: 'string' } }, required: ['command', 'result'] } },
    problems: { type: 'array', items: { type: 'string' }, description: 'what failed, was left out, or deviates from the brief, and why' },
    next_must_know: { type: 'string' },
    pictures: { type: 'array', items: { type: 'string' } },
  },
  required: ['finished', 'summary', 'commits', 'measured', 'checks', 'problems', 'next_must_know'],
}
const FINDINGS = {
  type: 'object',
  properties: {
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['blocker', 'major', 'minor'] },
          where: { type: 'string', description: 'file and line, or part of the animal' },
          problem: { type: 'string' },
          proof: { type: 'string', description: 'what you ran, compared or saw' },
          fix: { type: 'string' },
        },
        required: ['severity', 'where', 'problem', 'proof', 'fix'],
      },
    },
    checked: { type: 'array', items: { type: 'string' }, description: 'everything you checked and found right, with the command or comparison' },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['findings', 'checked', 'not_checked'],
}
const VERDICT = {
  type: 'object',
  properties: {
    all_pass: { type: 'boolean', description: 'every test, check and acceptance point passes and no blocker or major finding is open' },
    failures: { type: 'array', items: { type: 'string' } },
    open_findings: { type: 'array', items: { type: 'string' } },
    results: { type: 'array', items: { type: 'object', properties: { command: { type: 'string' }, result: { type: 'string' } }, required: ['command', 'result'] } },
    final_numbers: { type: 'string', description: 'old and new main dimensions and behavior figures, measured by you' },
    summary: { type: 'string' },
  },
  required: ['all_pass', 'failures', 'open_findings', 'results', 'final_numbers', 'summary'],
}

const TASK = {
 "animal": "Allosaurus fragilis",
 "tree": "/home/user/mesozoic-labs/proportions",
 "scratch": "/tmp/claude-0/s/175075497205/scratchpad/labs/allo",
 "brief": "/tmp/claude-0/s/175075497205/scratchpad/labs/allosaurus.md",
 "stage": "the body, its skin, the scripted walk, the settings, the tests, the generated files and the recordings (stages 1 to 3 of the brief). Texts, review page, pictures for the documents and the website come in a later run.",
 "groups": [
  [
   {
    "label": "body",
    "prompt": "YOUR PART: the body, first half of stage 1. Your tree is the main one, and nobody else writes there while you work. Your scratch folder is S/labs/allo/body. Another builder makes the skin at the same time in a tree of their own.\n\nAn earlier builder began this part and was stopped this morning. Read S/labs/allo/HANDOFF.md, part \"body\", first: the numbers of the old body are measured already (S/labs/allo/body/logs/base_*, `measure_all.sh TREE NAME`), do not measure them again. Two commits exist: `proportions.py` holds the joint places and, since the coordinator's last commit, the cross-sections of the whole body (`STATIONS`, `LEG_FLESH`, `half_width()`). Nothing else has changed yet.\n\nDo steps 1, 3 and 4 of the map (6.1) with the decisions of the brief:\n1. proportions.py is the one place for shared numbers. Add to it what both generators need and does not stand there yet. If a measurement forces you to change a number in it, write the change and the reason into S/labs/allo/HANDOFF.md at once, because the skin is built on the same file.\n2. build_anatomy.py: skeleton, masses, inertias, contact shapes, joint ranges, servos, springs, sensor box, camera, comments. Read the shared numbers from proportions.py. For the time until the skin is joined put the trial's surface.py in place (S/evidence/allosaurus/work_check/model_try/surface.py) with its origins taken from proportions.py, so that the model can be looked at and tested; the next stage replaces that file completely.\n   **Contact shapes, decided by the coordinator:** trunk, tail and neck become convex pieces that code makes from `STATIONS` and `half_width()`, so that skin and contact shapes come from one table. The ends of the pieces are those of the table in the handoff, rings have at most 16 points, and every piece lies 2 to 5 mm inside the skin. For head, thighs, shanks and metatarsi take the simplest shape whose density comes to 700 to 1,150 kg/m3 and that stays inside the flesh (an ellipsoid or a capsule if it fits, otherwise one or two convex pieces from `LEG_FLESH`). The pads and toes that carry the load stay simple round shapes. Keep the present name for the main piece of each part and number the others.\n   Convex pieces are written into the XML by the generator with vertices rounded to 0.1 mm, exactly mirrored for the right side. Look at how Triceratops and Compsognathus do it. Which shapes may touch which stays as it is today; the neighboring pieces of one body never collide with each other. Measure steps per second before and after: the new body may be at most 15 percent slower. If it is slower than that, use fewer points or fewer pieces and say so.\n3. solve_preloads.py with its test, after environments/velociraptor_mongoliensis/scripts/solve_preloads.py. Holding torques and kv in build_anatomy.py are what it computes.\n4. tests/test_adult_proportions.py after the Velociraptor's file of that name: joint distances, places, angles, outline of the contact shapes, masses, center of mass, joint ranges, symmetry, each joint at the origin of its body, contact shapes with the density of flesh, each with range, label and source from the evidence. It replaces the test of whole bone lengths in test_anatomy.py; the other statements of that test stay or become stricter.\n5. base_env.py of the animal (healthy_z_range with a distance to every pose of the digest harness, the force of 0.40 body weights, camera), the constants of the scripted walk and of the review scripts that repeat its speed. Tune the walk until all its tests pass, with stop and restart, and with the margins that it had before.\n6. The tests of the animal that the body moves (map 2.4), with new measured numbers and dates.\nMeasure the new body with the same tools as the old one (measure_all.sh, W/measure_model.py, W/statue_panel.py, W/noise_panel.py, W/walk_scaled.py, audit_motion). Compare the servos and ranges of the brief with what you measure: survival under action noise 0.10, 0.15 and 0.20 must not become worse than on the old body; if it does, find out why and report it. Look at the model from all sides with the contact shapes drawn in.\nDo not touch configs/, the manifests, the snapshot, the recordings or the shared tests: that is the next stage. List the tests that fail only because of that. Commit in sensible steps, early and often: a stopped run must lose nothing."
   },
   {
    "label": "skin",
    "tree": "/home/user/mesozoic-labs/allo-skin",
    "prompt": "YOUR PART: the skin, second half of stage 1. Your tree is /home/user/mesozoic-labs/allo-skin (branch work-allosaurus-skin), and nobody else writes there. Your scratch folder is S/labs/allo/skin. Another builder makes the skeleton at the same time in the main tree.\n\nAn earlier builder began this part and was stopped this morning. Read S/labs/allo/HANDOFF.md, part \"skin\", first. The tree already holds the trial's build_anatomy.py as a stand-in for the skeleton and proportions.py. In S/labs/allo/skin lie `env.sh`, `render.py` (fixed views of any model file), `head_table.py` (the head cuts of the evidence laid out along lines that keep their meaning) and `draft_surface.py` (the tables of a new surface.py and its plan: one hide from the tail tip to the snout, legs and arms as lofts that rise out of the flank through a smooth maximum). Use what is good in them, you are not bound to the plan.\nSince then the coordinator has put the cross-sections into proportions.py: `STATIONS` (trunk, tail and neck, the widest place already smoothed), `LEG_FLESH` and `half_width()`. Build the skin on them and drop the BODY table of the draft. The contact shapes come from the same table and lie 2 to 5 mm inside, so the skin must not run inside of these cuts. Do NOT commit the stand-in or the generated XML: you commit only surface.py, proportions.py if you had to add to it (say what), the test of the skin and, if the pigment changes, nothing else than the script that writes it. Look into S/labs/allo/HANDOFF.md from time to time in case a shared number had to change.\n\nMake surface.py anew where the evidence asks for it: shape of the sections, rings of the legs, head with its two crests, eye in its socket, nostril, ear, mouth line and separate lower jaw, arms with palm, three fingers and claws that grow out of the body, thigh that merges with the flank, metatarsus, toes, pads and claws. Read the part \"The look\" of the brief twice. Origins and ends come from proportions.py, never typed a second time. Skin weights stay smooth across tail joints, hip, knee, ankle and toe base: bend every joint to both ends of its range (ranges in decision 5) and look at the folds.\n\nThis is a small standard-library generator, not a sculpting program: be clever with lofts, closed ends, blended roots and a few extra rings where form matters (head, shoulder, hip, knee, foot), and spend triangles there and not on the plain tail. The generated XML stays below 480 kB, of which the contact shapes of the other builder may need about 25 kB: stay below 450.\nWork in rounds: render (MuJoCo, MUJOCO_GL=egl) side, front, top, three-quarter, and close views of head from the side, front and three-quarter, hands, feet, hip and shoulder; look at each picture; write down what is wrong; correct it. At least four rounds on the head and three on arms, thigh and feet. Compare with S/evidence/allosaurus/figures/checked_animal_three_views.png, checked_face_map.png and checked_feet_and_hands.png (private references, never copied into the repository), with Gilmore's skull plate at S/lead/allo/big-176.png and with how the present model looks (environments/allosaurus_fragilis/data/anatomical_review.jpg).\nMeasure the skin against the stations and rings of the evidence with a script of your own, put that check into environments/allosaurus_fragilis/tests/test_skin.py (outline within 10 mm, areas within 5 percent, closed ends, mirror symmetry, eyes, crests and claws at their places and sizes, no point far below the floor), and run it.\nSave and commit surface.py as soon as it runs, and again after every round: a stopped run must lose nothing. Report with the paths of your best pictures."
   }
  ],
  [
   {
    "label": "join and settings",
    "prompt": "YOUR PART: stage 2. Your tree is the main one, and nobody else writes there while you work. Your scratch folder is S/labs/allo/settings. Read S/labs/allo/HANDOFF.md and both reports first.\n\n1. Join: `git merge --no-ff -F <message file> work-allosaurus-skin`; in environments/allosaurus_fragilis/scripts/surface.py the skin's version wins completely, in proportions.py the main tree's. Build the model from the scripts, never merge the XML by hand. Run both builders' tests and look at the joined animal from all sides and close by; bend each joint once. If skin and contact shapes do not fit together, correct the smaller mistake and say which.\n2. Steps 5 to 9 of the map (6.1): measure doing nothing on Hold and Locomote, the certificate at six headings, action and spawn noise, Recover at several multiples (decision 9), the panel of the scripted walk, creep and stand bars, saturation pins, landing loads. Then every setting and its text in configs/allosaurus_fragilis (part 2.3 of the map, W/scale_settings.py lists the lines), the environment's docstring numbers, the pinned numbers in the animal's own and the shared tests (2.4, 2.5), comments in shared code that quote this animal's numbers (2.7, mind the fingerprints).\n3. Plant note 33 and the counters (decision 13), then the generated files in the order of 4.4 of the map, commit, then the two recordings on the clean tree in a commit of their own (new files, the old ones stay as records).\n4. All checks: the animal's own tests, every shared test that names it, the five shared files of the map in full, documentation links, landing records, package data, media tools, schedule budgets, retired names, catalog, snapshot --check, plant contract --check with main's manifest as baseline, symmetry --check, ruff, format, mypy. Then the complete test suite once, in independent parts behind heavy.sh or with two workers, and compare every failure with the untouched commit.\nWrite into S/labs/allo/HANDOFF.md a table of old and new numbers that the later texts will need (sizes, masses, balance, walk, landing loads, Hold, Locomote, Recover, noise, basin), each with the command that gave it."
   }
  ]
 ],
 "reviews": [
  {
   "key": "evidence, physics and look",
   "prompt": "Review the body itself. (a) Measure the compiled model with a script of your own and compare every one of the 134 rows of MODEL_COMPARISON.md with the evidence: which are inside, which outside, and is each one outside named with a reason? (b) Is the model exactly symmetric; does every joint turn about the right point; do masses, centers and inertias follow from the tables; do contact shapes lie inside the skin with the density of flesh; do the servo rules hold (solve_preloads gives the numbers in the file)? (c) Run the balance, noise, Recover and walk measurements again yourself with other seeds than the builders used. Watch the walk frame by frame in pictures: does a toe, the first toe, the belly or the tail touch what it should not? (d) Bend every joint to both ends of its range and look for tears, collapse and parts that pass through each other. (e) Look at the animal from all sides and close by as somebody who knows Allosaurus: head, crests, eye, mouth line, arms, hands, thigh, feet, tail. Say what still looks wrong, with a picture and what would repair it. (f) Do the new tests hold what they claim, with the ranges of the evidence, and would they notice the old mistake?"
  },
  {
   "key": "repository",
   "prompt": "Review everything around the body. (a) Every setting under configs/allosaurus_fragilis: does it follow the stated rule, does its text say what was measured, is a number of the old body left anywhere (search the whole tree for 1.8995, 1.90, 1482, 0.888, 0.743, 0.345, 0.35, 1.31, 5800, 2995 and the like near this animal)? (b) Tests: is any bar weaker than before, any test skipped or removed, any pinned number changed without a reason? Compare each changed test with `git show daf4bb43:<file>`. (c) Contract: counters, note 33, manifests, mirror map, catalog, digest snapshot (only lines of this animal may move), recordings (made on a clean tree of the committed plant, old files untouched), fingerprints. Run the --check commands. (d) Code: the two generators, proportions.py, solve_preloads.py: standard library only where it was, imports in both ways, no number typed twice, comments true, rebuilds the same bytes. (e) Run the animal's tests, the shared tests that name it, ruff, format and mypy yourself. (f) Commit messages: numbers right, the two lines at the end, no names. (g) File sizes, stray files, MUJOCO_LOG.TXT."
  }
 ],
 "checkNotes": "Run on the final commit: the animal's own tests; every shared test that names the animal; test_plant_contract_*, test_mjcf_assets, test_gait_morphology, test_species_catalog, test_documentation_links, test_landing_records, test_package_data, test_media_tools, test_schedule_budget_coherence, test_retired_species_identifiers in full; plant_contract --check with main's manifest as baseline; symmetry --check; species_catalog --check; digest_snapshot --block-optional-backends --check; ruff, format, mypy; a rebuild of the model in a temporary folder that gives the same bytes. Measure the main proportions, the mass, the balance (40 trials on Hold) and the walk once yourself."
}
const { animal, tree, site, scratch, brief, groups, reviews, checkNotes, stage, siteBase, base } = TASK
const COMMON = '/tmp/claude-0/s/175075497205/scratchpad/labs/COMMON_3.md'
const CHANGE = `\`git diff ${base || 'daf4bb43'}..HEAD\` in ${tree}` + (site ? ` and \`git diff ${siteBase || '9d797f6'}..HEAD\` in ${site}` : '')
const SCOPE = stage ? `This run covers only this part of the correction: ${stage} Report nothing as missing that belongs to a later part. ` : ''
const headIn = where => `You work on the correction of the ${animal} model in the repository copy ${where}${site ? ` and the website copy ${site}` : ''}. ${SCOPE}First read ${COMMON} completely, then ${brief} completely, then what they tell you to read. `
const head = headIn(tree)
const reports = []

for (const group of groups) {
  const before = reports.map(r => `### ${r.label}\n${JSON.stringify(r.report)}`).join('\n\n')
  const done = await parallel(group.map(step => () =>
    agent(`${headIn(step.tree || tree)}\n\n${step.prompt}\n\nReports of the earlier stages:\n${before || '(none, you are the first)'}`,
      { label: step.label, phase: 'Build', schema: REPORT }).then(report => ({ label: step.label, report }))))
  for (let i = 0; i < group.length; i++) reports.push(done[i] || { label: group[i].label, report: null })
  const bad = reports.slice(-group.length).filter(r => !r.report || !r.report.finished)
  log(`${animal}: ${group.map(s => s.label).join(' + ')} ${bad.length ? 'stopped' : 'finished'}`)
  if (bad.length) return { stopped_at: bad.map(b => b.label), reports }
}

const built = reports.map(r => `### ${r.label}\n${JSON.stringify(r.report)}`).join('\n\n')
const REVIEWER = `You are an independent reviewer. Do not edit, stage or commit anything in the repository copies; write only below ${scratch}/review. Do not trust the reports: open the files, run the commands and look at the pictures yourself. ` +
  `Report only what you can prove, with the proof, and say what you checked and found right. The whole change is ${CHANGE}. `
const found = (await parallel(reviews.map(r => () =>
  agent(`${head}\n\n${REVIEWER}\n\n${r.prompt}\n\nReports of the builders:\n${built}`, { label: `review: ${r.key}`, phase: 'Review', schema: FINDINGS })
    .then(f => ({ key: r.key, ...f }))))).filter(Boolean)
log(`${animal}: ${found.reduce((n, f) => n + f.findings.length, 0)} findings from ${found.length} of ${reviews.length} reviewers`)

let open = found.flatMap(f => f.findings.map(x => ({ by: f.key, ...x })))
let verdict = null
const fixes = []
for (let round = 1; round <= 2; round++) {
  if (open.length) {
    fixes.push(await agent(`${head}\n\nThe model is built and was reviewed. Work through these findings, round ${round}. Check each one yourself first; correct every one that is true, whatever its severity, and everything that follows from it ` +
      `(generated files, recorded values, texts, pictures). If a finding is wrong, say why. Then rerun the checks that your corrections can touch and commit. Add your part to ${scratch}/HANDOFF.md.\n\nFindings:\n${JSON.stringify(open)}\n\nReports of the builders:\n${built}`,
      { label: `fix ${round}`, phase: 'Fix', schema: REPORT }))
  }
  verdict = await agent(`${head}\n\nYou are the final check, round ${round}, and you have not worked on this change before. Do not edit or commit anything in the repository copies; write only below ${scratch}/check. ` +
    `${checkNotes}\n\nAlso confirm that each of these review findings is settled in the files as they are now, and look once more for anything a maintainer would object to in ${CHANGE}.\n\n` +
    `Findings:\n${JSON.stringify(open)}\n\nWhat the corrector says:\n${JSON.stringify(fixes[fixes.length - 1] || null)}`,
    { label: `check ${round}`, phase: 'Check', schema: VERDICT })
  log(`${animal}: check ${round} ${verdict && verdict.all_pass ? 'passes' : 'finds open points'}`)
  if (!verdict || verdict.all_pass) break
  open = [...verdict.failures, ...verdict.open_findings].map(p => ({ by: `check ${round}`, severity: 'major', where: '', problem: p, proof: '', fix: '' }))
}
return { animal, reports, findings: found, fixes, verdict }
