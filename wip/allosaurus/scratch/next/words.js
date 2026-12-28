export const meta = {
  name: 'correct-the-words-of-one-animal',
  description: 'Correct notes, sources and docstrings of one animal after the findings of the guide\'s checkers, then let an independent reader check every new sentence',
  phases: [
    { title: 'Correct', detail: 'one agent works in every true finding, words only' },
    { title: 'Check', detail: 'an independent reader compares every changed sentence with the evidence' },
  ],
}
// args: {name, folder, findings: path of the list, evidence: folder, guide: path, notes}
const S = '/tmp/claude-0/s/175075497205/scratchpad'
const R = '/home/user/mesozoic-skins'
const a = args
const REPORT = { type: 'object', properties: {
  done: { type: 'array', items: { type: 'string' }, description: 'each finding that was worked in, with file and line' },
  not_done: { type: 'array', items: { type: 'object', properties: { finding: { type: 'string' }, why: { type: 'string' } }, required: ['finding', 'why'] } },
  proof: { type: 'string', description: 'output of only_words.py, ruff and the help texts' },
  open: { type: 'array', items: { type: 'string' } },
}, required: ['done', 'not_done', 'proof', 'open'] }
const FAULTS = { type: 'object', properties: {
  faults: { type: 'array', items: { type: 'object', properties: { where: { type: 'string' }, says: { type: 'string' }, proof: { type: 'string' }, fix: { type: 'string' } }, required: ['where', 'says', 'proof', 'fix'] } },
  checked: { type: 'string' },
}, required: ['faults', 'checked'] }

const head = `The public repository ${R} holds life-size animals built in Blender by scripts from published measurements. The new one is ${a.name}, folder ${a.folder}. Its scripts read every number from ${a.folder}/sculpt/adult.json, where each group has value, range, basis (measured, estimated or chosen), confidence, sources and notes. ` +
  `The evidence is in ${a.evidence} (evidence.json, BRIEF.md, papers/). The guide of this folder is ${a.guide}. Python: ${S}/venv/bin/python, ruff: ${S}/labs-venv/bin/ruff. Write trial files only below ${S}/docs/stegosaurus/words/. No writes to GitHub, no commit, no push.\n${a.notes || ''}\n`

phase('Correct')
let report = await agent(`${head}\nYOUR TASK: two independent readers compared the notes, sources and docstrings of this folder with the evidence. Their findings are in ${a.findings}. Read all of them, then the files they name. Check each finding yourself in evidence.json or in the paper, and work in every one that is true, directly in ${R}.\n` +
  `Rules:\n- Words only. No number, list or switch that a script reads may change, and no name or key that a script uses. A printed range that nothing reads may be corrected. New keys only where a finding asks for them. ${S}/scripts/only_words.py ${R} ${a.folder} shows what changed: run it with ${S}/venv/bin/python at the end, and look for every changed string in the scripts, so that none of them is used by the code.\n` +
  `- Plain English for a reader who has never seen this project: short sentences, no jargon, nothing about the course of the work or earlier versions. "measured", "estimated" and "chosen" mean what tyrannosaurus_rex/sculpt/README.md and triceratops_horridus/sculpt/README.md say. Keep the tone, the order and the line width (120) of the files.\n` +
  `- Notes say the same as the guide. Where they differ, find out which is right, and correct the wrong one here or report it under open.\n- Two findings on the same line are one correction. Where both readers propose a wording, take the shorter one that is still exact.\n- Do not touch what no finding names, except the same mistake in another place of this folder: search for it.\n` +
  `At the end run: only_words.py, ruff check and ruff format --check on the folder, json.load of adult.json, make.py --help.`, { label: 'correct the words', phase: 'Correct', schema: REPORT })

for (let round = 1; round <= 2; round++) {
  phase('Check')
  const check = await agent(`${head}\nYOUR TASK: you are the independent reader and have not worked on this. Change nothing in ${R}. \`git -C ${R} diff -- ${a.folder}\` shows corrected notes, sources and docstrings. Compare every changed sentence, number and source with evidence.json and, where that does not settle it, with the paper itself. Look for: a statement that is stronger than its source; a wrong basis word; a source that does not say it; a contradiction to the guide or to another note; a changed value or key that a script reads (${S}/scripts/only_words.py, and search the scripts for each changed string); a sentence that a stranger has to read twice. ` +
    `Then read the list ${a.findings} and name every finding that is true and still not worked in. Only faults that you can prove, each with the exact new wording. An empty list is a good result.\n\nReport of the corrector:\n${JSON.stringify(report)}`, { label: `check the words ${round}`, phase: 'Check', schema: FAULTS })
  log(`round ${round}: ${check ? check.faults.length : 'no answer'} faults`)
  if (!check || !check.faults.length) return { report, check, rounds: round }
  report = await agent(`${head}\nYOUR TASK: an independent reader found these faults in the corrected notes, sources and docstrings of ${a.folder}. Check each one, correct what is true directly in ${R} (words only, no value or key that a script reads), and run ${S}/scripts/only_words.py ${R} ${a.folder}, ruff check, ruff format --check, json.load and make.py --help again.\n\n${JSON.stringify(check.faults)}`, { label: `correct again ${round}`, phase: 'Correct', schema: REPORT })
}
return { report, rounds: 2 }
