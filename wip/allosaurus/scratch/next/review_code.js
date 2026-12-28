export const meta = {
  name: 'review-one-animal-as-committed',
  description: 'Independent readers examine the committed scripts and finished files of one animal: errors when values are changed, readability, the finished files; then one agent tests every finding',
  phases: [
    { title: 'Review', detail: 'three reviewers with different questions' },
    { title: 'Verify', detail: 'one agent tests every finding and writes one patch' },
  ],
}
// args: {key, folder, name, commit, build, tries, notes, lenses (optional: only these)}
const S = '/tmp/claude-0/s/175075497205/scratchpad'
const R = '/home/user/mesozoic-skins'
const a = args
const FINDINGS = { type: 'object', properties: {
  findings: { type: 'array', items: { type: 'object', properties: {
    severity: { type: 'string', enum: ['wrong', 'fragile', 'unclear', 'polish'], description: 'wrong: the code or a file does not do what it says. fragile: it breaks or lies as soon as somebody changes a value that the guide invites to change. unclear: a maintainer would misread it. polish: worth a line' },
    where: { type: 'string', description: 'file:line' }, problem: { type: 'string' },
    proof: { type: 'string', description: 'command and output, or the lines that contradict each other' },
    fix: { type: 'string', description: 'exact old and new text' },
    changes_finished_files: { type: 'boolean', description: 'true if the fix changes a finished file (.blend, .skn, .png, adult.xml, .npz) after a rebuild' },
  }, required: ['severity', 'where', 'problem', 'proof', 'fix', 'changes_finished_files'] } },
  checked: { type: 'array', items: { type: 'string' }, description: 'what was checked and found right, one line each with how' },
  not_checked: { type: 'array', items: { type: 'string' } },
}, required: ['findings', 'checked', 'not_checked'] }
const VERIFIED = { type: 'object', properties: {
  confirmed: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['wrong', 'fragile', 'unclear', 'polish'] }, where: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string', description: 'in one or two sentences what the patch does there' }, changes_finished_files: { type: 'boolean' } }, required: ['severity', 'where', 'problem', 'fix', 'changes_finished_files'] } },
  rejected: { type: 'array', items: { type: 'object', properties: { finding: { type: 'string' }, why: { type: 'string' } }, required: ['finding', 'why'] } },
  patch: { type: 'string', description: 'path of one patch (git diff) with every confirmed finding that does not change a finished file, tested; or empty' },
  patch_tests: { type: 'string', description: 'what was run with the patch applied, and the result' },
  verdict: { type: 'string', description: 'can this animal be published as it is, and what must happen before' },
}, required: ['confirmed', 'rejected', 'patch', 'patch_tests', 'verdict'] }

const head = `You are one of the last independent readers before an animal is published. You have not worked on it. The public repository ${R} holds life-size animals built in Blender by scripts from published measurements. The new one is ${a.name}, folder ${a.folder}, as committed in ${a.commit}. ` +
  `The owner asked for "Blender models of high quality that are evidence-based". Read the front page ${R}/README.md, the guide ${a.folder}/sculpt/README.md and tools/sculptkit/README.md first.\n` +
  `Rules: other people work in ${R} at this moment, so change nothing there and run no build there. Make your own copy of the commit without git history: \`mkdir -p ${S}/review/${a.key}/code/YOUR_NAME && git -C ${R} archive ${a.commit} ${a.folder} tools README.md ruff.toml | tar -x -C ${S}/review/${a.key}/code/YOUR_NAME\` (large files come as Git LFS placeholders of 133 bytes: take the real ones from ${a.build} or from ${R}/${a.folder}, read only). ` +
  `Write only below ${S}/review/${a.key}/code/. Python with Blender, numba and MuJoCo: ${S}/venv/bin/python; ruff: ${S}/labs-venv/bin/ruff; MuJoCo without a screen: MUJOCO_GL=egl. ` +
  `The machine has 4 cores and 13.6 GB for everybody and is busy: set NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1, use nice -n 10, and start everything above 1 GB or one minute through \`${S}/scripts/heavy.sh COMMAND...\`, which waits for its turn. Long commands in the background, look every few minutes. Delete your large trial folders at the end. No writes to GitHub.\n` +
  `The anatomy, the evidence and the wording of the guide were checked by others: do not repeat that. Report only what you can prove, with the exact correction. Matters of taste are no findings. An empty list is a good result if you looked hard. Say what you checked.\n${a.notes || ''}`

const LENSES = {
  change: `Your question: **does the thing work in the hands of somebody who changes it?** The guide and adult.json invite people to change measurements, colors, joints and movement. Read all scripts of the animal with this question: which entry of adult.json has no effect or only half of its effect, where does a number in the code silently belong to today's value, what breaks on other values, what is computed for one side only, where are units or axes mixed up? ` +
    `Then try it. First run every step unchanged at the coarsest size that the options allow, then make these changes one after the other and run the steps that the guide names for them: ${a.tries}. Look at the results (clay.py, check.py, painted.py, a small picture of view.py): is the change there, on both sides, without holes, torn skin, joints outside of the body or silent nonsense? Does an unreasonable value stop with a message that helps?`,
  maintainer: `Your question: **would somebody who takes over this folder in a year understand it and dare to change it?** Read every script of the animal and every module of tools/sculptkit that is new or changed since origin/main and that this animal uses (\`git -C ${R} diff origin/main...${a.commit} --stat -- tools\`), line by line. Look for real errors first (wrong index, wrong sign, unused result, condition that never holds, exception that hides a fault, a random seed that depends on the machine, a file left open). ` +
    `Then: functions or constants that nobody uses, code that repeats a function of the kit or of another file, names or docstrings that say something else than the code does, magic numbers without a word, comments about earlier versions, functions that do three things. Compare the style with the finished animals (triceratops_horridus/sculpt, nanaimoteuthis_haggarti/sculpt): same order, same tone, same helpers. Every simplification that you propose must give the same finished files to the last bit; say so and why.`,
  files: `Your question: **are the finished files what the pages promise?** Do not use the project's own check scripts; write your own small ones. In the .blend (bpy): collections, names, visibility, units, scale of the objects, modifiers, vertex groups (every vertex bound, weights sum to 1, no group without a bone, no bone without a purpose), materials and images (all packed, right color space, which one goes to MuJoCo), actions and their last frames, cameras, render settings, unused data blocks, absolute or private paths and names in any string, what a click on F12 gives (one small picture at few samples). ` +
    `In MuJoCo: adult.xml loads without warnings, names, cameras, keyframes, joint ranges, skins of the pack against the meshes of the .blend (same shape at rest), the recorded movement (starts where it ends, no jump, no skin through skin or through the ground, both sides), what the window shows at the start. Run every command of the front page that applies to this animal, word for word with its name: export of the skin (is the pack the same afterwards?), export for the website, watching with --film and --still for every pose and every camera (very small sizes), and the release tool \`tools/release.py\` in a scratch clone (\`git clone --no-local --depth 1\` with GIT_LFS_SKIP_SMUDGE=1 from ${R}, deleted afterwards). Look at every picture yourself.`,
}
const keys = a.lenses || Object.keys(LENSES)
phase('Review')
const reviews = (await parallel(keys.map(k => () => agent(`${head}\n\n${LENSES[k]}`, { label: `${a.key}: ${k}`, phase: 'Review', schema: FINDINGS }).then(r => r && ({ key: k, ...r }))))).filter(Boolean)
const all = reviews.flatMap(r => r.findings.map(f => ({ by: r.key, ...f })))
log(`${all.length} findings from ${reviews.length} of ${keys.length} reviewers`)
const rest = { checked: reviews.flatMap(r => r.checked.map(c => `${r.key}: ${c}`)), not_checked: reviews.flatMap(r => r.not_checked.map(c => `${r.key}: ${c}`)), missing: keys.filter(k => !reviews.some(r => r.key === k)) }
if (!all.length) return { confirmed: [], rejected: [], patch: '', verdict: 'no findings', ...rest }

phase('Verify')
const v = await agent(`${head}\n\nYou are the last one. The reviewers sent the findings below. Test every one yourself: run the command, read the lines. Reject what is wrong, already settled, or a matter of taste, and merge duplicates. ` +
  `Then write one patch against ${a.commit} (${S}/review/${a.key}/code/confirmed.patch, made with git diff in a scratch clone or with diff -u, so that \`git apply\` takes it in the root of the repository) with all confirmed findings that leave the finished files unchanged after a rebuild. Leave out what would change a finished file and list it instead. ` +
  `Test the patch: ruff check and ruff format --check, every script loads, make.py --help and view.py --help, the steps that the changes touch at the coarsest size with the same result before and after (compare the arrays of the .npz files bit by bit), and the full step only where nothing smaller can prove it. Order the confirmed findings by how much they matter.\n\n${JSON.stringify(all)}`, { label: `${a.key}: verify`, phase: 'Verify', schema: VERIFIED })
return { ...(v || { unverified: all }), ...rest }
