export const meta = {
  name: 'write-one-guide',
  description: 'Draft the guide of one sculpture, let an independent reader check every claim in it and in the measurement file, then correct it',
  phases: [
    { title: 'Write', detail: 'one writer' },
    { title: 'Check', detail: 'one reader tests every claim against the evidence and the finished shape, another reads it as a stranger and tries every command' },
    { title: 'Correct', detail: 'one editor tests the findings and corrects the draft' },
  ],
}
// args: {key, folder, name, paths, extra}
const S = '/tmp/claude-0/s/175075497205/scratchpad'
const a = args
const WRITTEN = { type: 'object', properties: {
  path: { type: 'string' }, lines: { type: 'number' },
  placeholders: { type: 'array', items: { type: 'string' }, description: 'every placeholder with what belongs there and who or which file will know it' },
  unsupported: { type: 'array', items: { type: 'object', properties: { where: { type: 'string', description: 'file and key or line' }, says: { type: 'string' }, evidence: { type: 'string' }, fix: { type: 'string' } }, required: ['where', 'says', 'evidence', 'fix'] }, description: 'statements in adult.json, comments or docstrings that evidence.json does not support' },
  open_questions: { type: 'array', items: { type: 'string' } },
}, required: ['path', 'lines', 'placeholders', 'unsupported', 'open_questions'] }
const CHECKED = { type: 'object', properties: {
  draft: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['wrong', 'overclaimed', 'missing', 'unclear', 'style'] }, where: { type: 'string', description: 'quote of the sentence or row' }, problem: { type: 'string' }, proof: { type: 'string', description: 'key in evidence.json, page or quote of the source, measurement of the mesh, or line of code' }, fix: { type: 'string', description: 'the new wording' } }, required: ['severity', 'where', 'problem', 'proof', 'fix'] } },
  repository: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['wrong', 'overclaimed', 'missing', 'style'] }, where: { type: 'string', description: 'file and key or line' }, says: { type: 'string' }, proof: { type: 'string' }, fix: { type: 'string' } }, required: ['severity', 'where', 'says', 'proof', 'fix'] }, description: 'the same for adult.json, view.py, docstrings and comments of the scripts of this animal, the list of the writer included where it is right' },
  checked: { type: 'string', description: 'how many statements and numbers were checked, against what, and which could not be' },
}, required: ['draft', 'repository', 'checked'] }
const DONE = { type: 'object', properties: { path: { type: 'string' }, corrected: { type: 'number' }, not_followed: { type: 'array', items: { type: 'string' }, description: 'finding and reason' }, placeholders: { type: 'array', items: { type: 'string' } }, repository_findings: { type: 'string', description: 'path of the list for the scripts' }, summary: { type: 'string' } }, required: ['path', 'corrected', 'not_followed', 'placeholders', 'repository_findings', 'summary'] }
const base = `Read ${S}/next/DOCUMENTATION_2.md completely first; it is the common part of your task. Your animal is ${a.name}: folder /home/user/mesozoic-skins/${a.folder}, evidence ${S}/evidence/${a.key}/, your folder ${S}/docs/${a.key}/ (make it).\n\nPATHS AND WHAT IS FINAL\n${a.paths}\n\nWHAT THIS GUIDE MUST NOT GET WRONG\n${a.extra}\n\n`

phase('Write')
const w = await agent(`${base}You are the writer. Read the evidence, adult.json, all scripts of the animal, the two finished guides that are the pattern, and the front page. Look at the pictures so that you know what the reader sees. Then write ${S}/docs/${a.key}/README.md. ` +
  'Take each number of the table from evidence.json and compare it with what the finished shape has (check.txt or check.py, or measure form.npz): the guide describes this sculpture. While you read, collect every statement of adult.json, docstrings and comments that the evidence does not support, and put them into "unsupported". ' +
  'Read your draft again as a stranger, with only the folder in front of you: is every sentence needed, true and easy? Shorten.', { label: `${a.key}: write`, phase: 'Write', schema: WRITTEN })
if (!w) return { animal: a.key, failed: 'writer' }

phase('Check')
const [facts, reader] = await parallel([
  () => agent(`${base}You are the independent checker of the facts. The draft is ${w.path}. You have not seen it before, and you trust neither it nor adult.json. Take it sentence by sentence and row by row: does evidence.json say this, with this basis, this confidence, this source? Is the source marked as opened? ` +
    'Does the finished shape really have this size (measure form.npz yourself)? For the ten claims that matter most to a specialist, open the source itself again if the evidence folder holds a copy or it is freely readable online, and compare with its words. ' +
    'Look for what a specialist would miss, and for choices that read like facts. Then go through adult.json completely (basis, confidence, range, source of every entry against evidence.json) and through the docstrings and comments of the scripts, for claims about the animal that are not supported. ' +
    `The writer already suspected these, test them too: ${JSON.stringify(w.unsupported)}\nReport only what you can prove, each with the corrected wording. Do not change any file.`, { label: `${a.key}: check facts`, phase: 'Check', schema: CHECKED }),
  () => agent(`${base}You are the stranger who opens the folder on GitHub. The draft is ${w.path}. You know nothing about how it was made. Three readings: (1) as a teacher without technical training: which sentence do you have to read twice, which word is not explained, what do you want to know that is not there, where does the text claim more than it can? ` +
    '(2) As a Blender artist who wants to change a color, a length, a pose: follow the instructions word for word in a copy of the repository without git (`git -C /home/user/mesozoic-skins checkout-index` or `tar`, in your own folder below S/docs/' + a.key + '/try/, Python S/venv/bin/python, at the coarsest size that the options allow, never a full build). Does every command, option, file name, view name, control and link exist and do what the text says? Compare the file table with the files one by one. ' +
    '(3) As the editor of the repository: does it have the same order, headings, table heads and tone as the finished guides, no repetition, lines up to 120 characters outside of tables, American spelling, no word about how the work was organized, no private path? Do all links to headings of the front page and of the kit\'s guide lead somewhere (compute the anchors)? ' +
    'Also read view.py, the docstring of make.py and the help texts with the same eyes. Report only what you can prove, each with the corrected wording. Do not change any file of the repository or the draft. Delete your copy at the end.', { label: `${a.key}: check as a stranger`, phase: 'Check', schema: CHECKED }),
])
if (!facts && !reader) return { animal: a.key, failed: 'checkers', written: w }

phase('Correct')
const done = await agent(`${base}You are the editor. The draft is ${w.path}. Two independent readers sent the findings below. Test each one that changes a fact, then correct the draft; where you do not follow a finding, say why. Also write ${S}/docs/${a.key}/repository_findings.md: the findings about adult.json, view.py and the scripts that you confirmed, ` +
  'ordered by file, each with the exact place, what it says and what it should say, so that somebody can work through the list without thinking. Then read the whole guide once more from top to bottom: one voice, no repetition, no sentence that needs the evidence folder to be understood, 120 to 190 lines.\n\n' +
  `Findings about facts:\n${JSON.stringify(facts)}\n\nFindings of the stranger:\n${JSON.stringify(reader)}\n\nPlaceholders of the writer: ${JSON.stringify(w.placeholders)}\nIts open questions: ${JSON.stringify(w.open_questions)}`, { label: `${a.key}: correct`, phase: 'Correct', schema: DONE })
return { animal: a.key, guide: done, written: w, checked: { facts: facts && facts.checked, reader: reader && reader.checked } }
