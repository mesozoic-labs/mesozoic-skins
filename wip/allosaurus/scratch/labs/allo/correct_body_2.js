export const meta = {
  name: 'finish-allosaurus-training-model',
  description: 'Allosaurus training model: settings, records and tests for the corrected body, independent reviews, corrections, final check',
  phases: [
    { title: 'Build', detail: 'settings, generated files, recordings, all checks' },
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
    "label": "settings, records and checks",
    "prompt": "YOUR PART: stage 2, from the joined body to a state that can be reviewed. Your tree is /home/user/mesozoic-labs/proportions, and nobody else writes there while you work. Your scratch folder is S/labs/allo/settings (S = /tmp/claude-0/s/175075497205/scratchpad).\n\nWhere things stand: body and skin are finished and joined in commit 824c9565, main is merged in (54afeb64). The builder of the body was stopped on 28 December while repeating its last measurements; it had written no report. Read S/labs/allo/HANDOFF.md, S/labs/allo/REPORT_skin.json (the report of the skin), the messages of the commits daf4bb43..824c9565, and look through S/labs/allo/body: `logs/final_*` and `logs/certificate.txt` hold the last measurements, `overlay.py` the settings that the body was tried with (cruise 0.33 m/s, scales 0.47, tracking window 1.25 s, stand displacement 0.07 m), `try` and `join` scratch copies with fresh generated files in which every test of the animal passed.\nThe generated XML, the texture, the plant manifest, the mirror map, the catalog and the snapshot in the tree are NOT up to date yet.\n\n1. Build the model from the scripts (never merge the XML by hand). Run the animal's tests. Look at the joined animal from all sides and close by, and bend each joint once. If skin and contact shapes do not fit together, correct the smaller mistake and say which. `compare_all.py` and the two measuring scripts in the body's folder stumble over the new skin's names and the 0.6 mm of contact depth: repair your own copies, and give the 134 rows of the comparison for the joined model.\n2. Steps 5 to 9 of the map (6.1), with what main has brought since: measure doing nothing on Hold and Locomote with main's new charge for the work of the motors (is the weight of 40.0 right for a body with other servos? It is counted per body weight and home height; measure the charge of the old body on main and of the new one, and compare with what the document about Hold effort says), the certificate at six headings, action and spawn noise, Recover at several multiples (decision 9; Recover now comes straight after Hold in the curriculum, and main calibrates whether a perfect policy can pass the gate and where pushes land: run that check too), the panel of the scripted walk, creep and stand bars, saturation pins, landing loads. Then every setting and its text in configs/allosaurus_fragilis (part 2.3 of the map, W/scale_settings.py lists the lines), the environment's docstring numbers, the pinned numbers in the animal's own and the shared tests (2.4, 2.5, and the new files named in COMMON_3.md), comments in shared code that quote this animal's numbers (2.7, mind the fingerprints).\n3. Plant note 33 and the counters (decision 13), then the generated files in the order of 4.4 of the map, commit, then the two recordings on the clean tree in a commit of their own (new files, the old ones stay as records).\n4. All checks: the animal's own tests, every shared test that names it, the five shared files of the map in full, documentation links, landing records, package data, media tools, schedule budgets, retired names, catalog, snapshot --check, plant contract --check with main's manifest as baseline, symmetry --check, ruff, format, mypy. Then the complete test suite once, in independent parts behind heavy.sh or with two workers, and compare every failure with the untouched commit 0fe7c0fd (a clean copy made with `git archive`, not a worktree switch).\nCommit after each finished step, so that nothing is lost if you are stopped.\nWrite into S/labs/allo/HANDOFF.md a table of old and new numbers that the later texts will need (sizes, masses, balance, walk, landing loads, Hold, Locomote, Recover, noise, basin), each with the command that gave it."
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
   "prompt": "Review everything around the body. (a) Every setting under configs/allosaurus_fragilis: does it follow the stated rule, does its text say what was measured, is a number of the old body left anywhere (search the whole tree for 1.8995, 1.90, 1482, 0.888, 0.743, 0.345, 0.35, 1.31, 5800, 2995 and the like near this animal)? (b) Tests: is any bar weaker than before, any test skipped or removed, any pinned number changed without a reason? Compare each changed test with `git show 0fe7c0fd:<file>`. (c) Contract: counters, note 33, manifests, mirror map, catalog, digest snapshot (only lines of this animal may move), recordings (made on a clean tree of the committed plant, old files untouched), fingerprints. Run the --check commands. (d) Code: the two generators, proportions.py, solve_preloads.py: standard library only where it was, imports in both ways, no number typed twice, comments true, rebuilds the same bytes. (e) Run the animal's tests, the shared tests that name it, ruff, format and mypy yourself. (f) Commit messages: numbers right, the two lines at the end, no names. (g) File sizes, stray files, MUJOCO_LOG.TXT."
  }
 ],
 "checkNotes": "Run on the final commit: the animal's own tests; every shared test that names the animal; test_plant_contract_*, test_mjcf_assets, test_gait_morphology, test_species_catalog, test_documentation_links, test_landing_records, test_package_data, test_media_tools, test_schedule_budget_coherence, test_retired_species_identifiers in full; plant_contract --check with main's manifest as baseline; symmetry --check; species_catalog --check; digest_snapshot --block-optional-backends --check; ruff, format, mypy; a rebuild of the model in a temporary folder that gives the same bytes. Measure the main proportions, the mass, the balance (40 trials on Hold) and the walk once yourself.",
 "base": "0fe7c0fd"
}
const { animal, tree, site, scratch, brief, groups, reviews, checkNotes, stage, siteBase, base } = TASK
const COMMON = '/tmp/claude-0/s/175075497205/scratchpad/labs/COMMON_3.md'
const CHANGE = `\`git diff ${base || '0fe7c0fd'}..HEAD\` in ${tree}` + (site ? ` and \`git diff ${siteBase || '9d797f6'}..HEAD\` in ${site}` : '')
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
