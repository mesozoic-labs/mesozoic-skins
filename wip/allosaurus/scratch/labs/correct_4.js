export const meta = {
  name: 'correct-model-proportions',
  description: 'Correct one main-repo model to the checked proportions: build, dependents, texts, independent reviews, fixes, final check',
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

const { animal, tree, site, scratch, brief, groups, reviews, checkNotes, stage, siteBase, base } = args
const COMMON = '/tmp/claude-0/s/175075497205/scratchpad/labs/COMMON_3.md'
const CHANGE = `\`git diff ${base || 'daf4bb43'}..HEAD\` in ${tree}` + (site ? ` and \`git diff ${siteBase || 'bb75131'}..HEAD\` in ${site}` : '')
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
