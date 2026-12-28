export const meta = {
  name: 'read-the-scripts-of-one-animal',
  description: 'Three independent readers go through the scripts of one animal and the new shared modules line by line; then one agent tests every finding and writes one patch',
  phases: [
    { title: 'Read', detail: 'shape, paint and movement, shared kit' },
    { title: 'Verify', detail: 'one agent tests every finding and writes one patch' },
  ],
}
// args: {key, folder, name, commit, scopes: [{key, files, also}], notes, verify}
const S = '/tmp/claude-0/s/175075497205/scratchpad'
const R = '/home/user/mesozoic-skins'
const a = args
const FINDINGS = { type: 'object', properties: {
  findings: { type: 'array', items: { type: 'object', properties: {
    severity: { type: 'string', enum: ['wrong', 'fragile', 'unclear', 'polish'], description: 'wrong: the code does not do what it says. fragile: it breaks or lies as soon as somebody changes a value that a note invites to change. unclear: a maintainer would misread it. polish: worth a line' },
    where: { type: 'string', description: 'file:line' }, problem: { type: 'string' },
    proof: { type: 'string', description: 'command and output, or the lines that contradict each other' },
    fix: { type: 'string', description: 'exact old and new text' },
    changes_finished_files: { type: 'boolean', description: 'true if the fix changes the shape, the paint, the joints or the movement of today by a single bit' },
  }, required: ['severity', 'where', 'problem', 'proof', 'fix', 'changes_finished_files'] } },
  checked: { type: 'array', items: { type: 'string' }, description: 'what was checked and found right, one line each with how' },
  not_checked: { type: 'array', items: { type: 'string' } },
}, required: ['findings', 'checked', 'not_checked'] }
const VERIFIED = { type: 'object', properties: {
  confirmed: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['wrong', 'fragile', 'unclear', 'polish'] }, where: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string', description: 'in one or two sentences what the patch does there' }, changes_finished_files: { type: 'boolean' }, in_patch: { type: 'boolean' } }, required: ['severity', 'where', 'problem', 'fix', 'changes_finished_files', 'in_patch'] } },
  rejected: { type: 'array', items: { type: 'object', properties: { finding: { type: 'string' }, why: { type: 'string' } }, required: ['finding', 'why'] } },
  patch: { type: 'string', description: 'path of one tested patch, or empty' },
  patch_tests: { type: 'string', description: 'what was run with the patch applied, and the result' },
  not_checked: { type: 'array', items: { type: 'string' } },
}, required: ['confirmed', 'rejected', 'patch', 'patch_tests', 'not_checked'] }

const head = `You read the scripts of an animal before it is published. You have not worked on them. The public repository ${R} holds life-size animals built in Blender by scripts from published measurements. The new one is ${a.name}, folder ${a.folder}, as committed in ${a.commit}. ` +
  `The owner asked for "Blender models of high quality that are evidence-based". Read the front page ${R}/README.md, tools/sculptkit/README.md and, as the pattern of a finished folder, ${R}/triceratops_horridus/sculpt/README.md first.\n` +
  `Rules: other people work in ${R} at this moment, so change nothing there and run no build there. Make your own copy without git history: \`mkdir -p ${S}/review/${a.key}/code/YOUR_NAME && git -C ${R} archive ${a.commit} ${a.folder} tools triceratops_horridus/sculpt README.md ruff.toml | tar -x -C ${S}/review/${a.key}/code/YOUR_NAME\`. ` +
  `Write only below ${S}/review/${a.key}/code/. Python with Blender, numba and MuJoCo: ${S}/venv/bin/python (import bpy before mathutils); ruff: ${S}/labs-venv/bin/ruff; MuJoCo without a screen: MUJOCO_GL=egl. ` +
  `The machine has 4 cores and 13.6 GB for everybody and is busy with the last build of this very animal: set NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1, use nice -n 15, and start everything above 1 GB or one minute through \`${S}/scripts/heavy.sh COMMAND...\`, which waits for its turn. Long commands in the background, look every few minutes. Delete your large trial folders at the end. No writes to GitHub.\n` +
  `${a.notes}\n` +
  `Report only what you can prove, with the exact correction. Matters of taste are no findings. An empty list is a good result if you looked hard. Say what you checked.`

const question = `Your question: **would somebody who takes over this folder in a year understand it and dare to change it, and does it then still work?** Read every line of your files. Look for real errors first: wrong index, wrong sign, wrong unit or axis, something computed for one side only, unused result, a condition that never holds, NaN that slips through a comparison, an exception that hides a fault, a seed that depends on the machine, a file left open. ` +
  `Then what breaks on other values: which entry of adult.json is read by nobody or has only half of the effect that its name or note promises, which number in the code silently belongs to today's value, which stated range stops the build or is cut off without a word (try the ends on the one part or on a coarse grid)? ` +
  `Then what a maintainer would misread: names, docstrings and notes that say something else than the code does, comments about earlier versions, bare numbers without a word, functions or constants that nobody uses, code that repeats the kit or another file. Compare the style with triceratops_horridus/sculpt: same order, same tone, same helpers. ` +
  `The people who wrote these files had the list ${S}/next/CODE_LESSONS.md, made from the review of another animal: check whether each of its points really holds here.`

phase('Read')
const reviews = (await parallel(a.scopes.map(s => () => agent(`${head}\n\n${question}\n\nYour files: ${s.files}\n${s.also || ''}`, { label: `${a.key}: ${s.key}`, phase: 'Read', schema: FINDINGS }).then(r => r && ({ key: s.key, ...r }))))).filter(Boolean)
const all = reviews.flatMap(r => r.findings.map(f => ({ by: r.key, ...f })))
log(`${all.length} findings from ${reviews.length} of ${a.scopes.length} readers`)
const rest = { checked: reviews.flatMap(r => r.checked.map(c => `${r.key}: ${c}`)), not_checked: reviews.flatMap(r => r.not_checked.map(c => `${r.key}: ${c}`)), missing: a.scopes.filter(s => !reviews.some(r => r.key === s.key)).map(s => s.key) }
if (!all.length) return { confirmed: [], rejected: [], patch: '', ...rest }

phase('Verify')
const v = await agent(`${head}\n\nYou are the last one. The readers sent the findings below. Test every one yourself: run the command, read the lines. Reject what is wrong, already settled, or a matter of taste, and merge duplicates. ` +
  `Then write one patch (${S}/review/${a.key}/code/scripts.patch, made with git diff in a scratch clone or with diff -u, so that \`git apply\` takes it in the root of the repository) with all confirmed findings that leave the finished animal unchanged to the last bit. ` +
  `Leave out what would change the shape, the paint, the joints or the movement, and list it instead with in_patch false. Make the patch against the newest state: ${a.verify}\n` +
  `Order the confirmed findings by how much they matter.\n\n${JSON.stringify(all)}`, { label: `${a.key}: verify`, phase: 'Verify', schema: VERIFIED })
return { ...(v || { unverified: all }), readers_checked: rest.checked, readers_not_checked: rest.not_checked, missing: rest.missing }
