export const meta = {
  name: 'review-whole-pull-request',
  description: 'Three independent readers look at the whole pull request of the sculptures as it will stand on GitHub; one agent then tests every finding and writes one patch',
  phases: [
    { title: 'Read', detail: 'moved code, pages and texts, release and merge' },
    { title: 'Verify', detail: 'one agent tests every finding and writes one patch' },
  ],
}
// args: {tree, head, base, draft, out, notes}
const S = '/tmp/claude-0/s/175075497205/scratchpad'
const a = args
const FINDINGS = { type: 'object', properties: {
  findings: { type: 'array', items: { type: 'object', properties: {
    severity: { type: 'string', enum: ['wrong', 'fragile', 'unclear', 'polish'], description: 'wrong: a statement, link, command or piece of code is not right. fragile: it breaks as soon as somebody uses or changes it as the pages invite to. unclear: a visitor or maintainer would misread it. polish: worth a line' },
    where: { type: 'string', description: 'file:line' }, problem: { type: 'string' },
    proof: { type: 'string', description: 'command and output, or the lines that contradict each other' },
    fix: { type: 'string', description: 'exact old and new text' },
    changes_finished_files: { type: 'boolean', description: 'true if the fix changes a .blend, .skn, .png, adult.xml or .npz after a rebuild' },
  }, required: ['severity', 'where', 'problem', 'proof', 'fix', 'changes_finished_files'] } },
  checked: { type: 'array', items: { type: 'string' }, description: 'what was checked and found right, one line each with how' },
  not_checked: { type: 'array', items: { type: 'string' } },
}, required: ['findings', 'checked', 'not_checked'] }
const VERIFIED = { type: 'object', properties: {
  confirmed: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['wrong', 'fragile', 'unclear', 'polish'] }, where: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string', description: 'in one or two sentences what the patch does there' }, changes_finished_files: { type: 'boolean' } }, required: ['severity', 'where', 'problem', 'fix', 'changes_finished_files'] } },
  rejected: { type: 'array', items: { type: 'object', properties: { finding: { type: 'string' }, why: { type: 'string' } }, required: ['finding', 'why'] } },
  patch: { type: 'string', description: 'path of one patch with every confirmed finding that leaves the finished files unchanged, tested; or empty' },
  draft_changes: { type: 'array', items: { type: 'string' }, description: 'corrections of the text of the pull request: exact old and new sentence' },
  patch_tests: { type: 'string', description: 'what was run with the patch applied, and the result' },
  verdict: { type: 'string', description: 'can this pull request be opened as it is, and what must happen before' },
}, required: ['confirmed', 'rejected', 'patch', 'draft_changes', 'patch_tests', 'verdict'] }

const head = `You are one of the last independent readers before a pull request is opened in a public GitHub repository of life-size prehistoric animals, built in Blender by scripts from published measurements. You have not worked on it. The owner asked for "Blender models of high quality that are evidence-based". ` +
  `This pull request adds two animals, Stegosaurus stenops and Keuppia levante, moves code that several animals share into tools/sculptkit/, and makes release 0.2.0.\n` +
  `The whole state as it will stand on GitHub is the checked-out tree ${a.tree} (commit ${a.head}); what is on main today is ${a.base}. See it with \`git -C ${a.tree} diff ${a.base} ${a.head} -- PATH\` and \`git -C ${a.tree} show ${a.base}:PATH\`. Large files (.blend, .skn, .png in demo_skin) are Git LFS placeholders of 133 bytes in this tree. The real ones lie in /home/user/mesozoic-skins (read only). The planned text of the pull request is ${a.draft} (words in curly brackets are still open).\n` +
  `Rules: change nothing in ${a.tree} and nothing in /home/user/mesozoic-skins, no commits, no checkout, no pushing, no writes to GitHub or anywhere else outside; never run tools/release.py with --publish. Write only below ${a.out}/YOUR_NAME/. For trials make a copy without git history: \`git -C ${a.tree} archive ${a.head} | tar -x -C ${a.out}/YOUR_NAME/tree\`. Python with Blender, numba and MuJoCo: ${S}/venv/bin/python; ruff: ${S}/labs-venv/bin/ruff; MuJoCo without a screen: MUJOCO_GL=egl. ` +
  `The machine has 4 cores and is busy with other jobs: read rather than run. Set NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1, use nice -n 10, and start everything above 1 GB or one minute through \`${S}/scripts/heavy.sh COMMAND...\`, which waits for its turn (that can take half an hour). Do not rebuild a whole animal. Delete large trial folders at the end.\n` +
  `Two other groups looked at the anatomy, the evidence, the wording of both guides and the scripts of the two new animals line by line, and all six animals were rebuilt with the shared tools: the published ones come out the same. Do not repeat that. Look at what falls between: the change as a whole. Report only what you can prove, with the exact correction (old and new text). Matters of taste are no findings. An empty list is a good result if you looked hard. Say what you checked.\n${a.notes || ''}`

const LENSES = {
  moved: `Your question: **is the code that moved into tools/sculptkit/ whole, and is nothing left behind?** Read the diff of tools/, ruff.toml, triceratops_horridus/, nanaimoteuthis_haggarti/, velociraptor_mongoliensis/ and tyrannosaurus_rex/ completely, line by line, and the modules of the kit as they are now. ` +
    `Look for: a function whose moved version does something else than the old one for the values that an animal hands in (compare old and new text); names, files or functions in docstrings, comments, guides, adult.json and error messages that no longer exist or have moved (write a small script that takes every \`name.py\` and every back-quoted function name from all .md, .py and .json files and looks whether it exists there); imports, functions, arguments and constants that nobody uses any more in any of the six animals or in the kit; a module of the kit that knows an animal by name or holds one of its numbers; two functions in the kit that do the same; circular imports; modules that cannot be loaded without Blender although their text says so; what tools/sculptkit/README.md promises about each module (does each named function exist, with these arguments, and does it do that?). ` +
    `Then follow the kit's guide as somebody who starts a seventh animal: is a step missing?`,
  pages: `Your question: **does a stranger who reads these pages get right and consistent answers?** Read completely: README.md, CHANGELOG.md, tools/sculptkit/README.md, both new guides (stegosaurus_stenops/sculpt/README.md, keuppia_levante/sculpt/README.md), the changed lines of the older guides, and the text of the pull request. ` +
    `Check with small scripts, not by eye: every relative link and every #anchor (GitHub's rules for headings) in all .md files; every number that stands in more than one place (front page, changelog, guides, adult.json, adult.xml, text of the pull request: length, weight, speed, frames, triangles, megabytes, minutes, number of plates, scales, suckers, bones, joints) against the others and against the files themselves; every command (does the script exist, does it know this option: \`--help\`); every table of files against the folder; the packages that the front page tells people to install against what the scripts import; the claims of the pull request text against the diff. ` +
    `Every sentence must be right as it stands, understandable without knowing our work, in plain and correct American English, without praise of our own work and without words about how the work went. Is it clear everywhere what is measured, what is estimated and what is chosen? Is anything said about the living animals that the guides do not back? Is anything private in it (names of people who worked on it, mail addresses, local paths, session links in files)? Are the licenses of taken data named where they must be (the bones from a CC BY 4.0 scan)?`,
  release: `Your question: **will the merge and the release work, on GitHub and for everybody who clones it afterwards?** Read .github/workflows, tools/release.py, .gitattributes, .gitignore, ruff.toml and the front page's part about versions. ` +
    `In a scratch clone (\`GIT_LFS_SKIP_SMUDGE=1 git clone --no-local /home/user/mesozoic-skins ${a.out}/YOUR_NAME/clone\`, then fetch ${a.head} from ${a.tree}; deleted at the end) play it through: merge the commit into a local main with a merge commit, run what the workflows run on a pull request and after the merge (without publishing: read what --publish would do and check its inputs by hand, for example the text that it takes from the changelog and the list of animals), and what happens at the next change of one of the new animals. ` +
    `Check every file of the change: .blend, .skn and .png of demo_skin are LFS placeholders and point to objects that exist in /home/user/mesozoic-skins/.git/lfs/objects or on GitHub (size and sha256 equal to the finished file); nothing large slipped in as a normal file (list all above 500 kB and say whether it belongs there); no trial, cache, log or backup file; file modes, line endings, file names that differ only in case, names that Windows refuses; every .json and .xml parses; every .npz loads without pickle and holds nothing private in its strings; every script compiles with Python 3.11 and with 3.13 syntax (\`ast.parse\` with feature_version; say which versions the front page asks for); \`ruff check .\` and \`ruff format --check .\`; the tools of the front page (tools/export_skin.py, export_web.py, build_starter.py, export_training_skin.py) still load and show their help. ` +
    `Read the finished files' strings (.blend with bpy: file paths, names, texts; .skn; .png metadata) for private paths or names.`,
}
phase('Read')
const reviews = (await parallel(Object.keys(LENSES).map(k => () => agent(`${head}\n\n${LENSES[k]}`, { label: `read: ${k}`, phase: 'Read', schema: FINDINGS }).then(r => r && ({ key: k, ...r }))))).filter(Boolean)
const all = reviews.flatMap(r => r.findings.map(f => ({ by: r.key, ...f })))
log(`${all.length} findings from ${reviews.length} of 3 readers`)
const rest = { checked: reviews.flatMap(r => r.checked.map(c => `${r.key}: ${c}`)), not_checked: reviews.flatMap(r => r.not_checked.map(c => `${r.key}: ${c}`)), missing: Object.keys(LENSES).filter(k => !reviews.some(r => r.key === k)) }
if (!all.length) return { confirmed: [], rejected: [], patch: '', draft_changes: [], verdict: 'no findings', ...rest }
phase('Verify')
const v = await agent(`${head}\n\nYou are the last one. The readers sent the findings below. Test every one yourself: run the command, read the lines. Reject what is wrong, already settled, or a matter of taste, and merge duplicates. ` +
  `Then write one patch against ${a.head} (${a.out}/confirmed.patch, made with git diff in a scratch clone or with diff -u, so that \`git apply\` takes it in the root of the repository) with all confirmed findings that leave the finished files unchanged after a rebuild; list the others. Corrections of the text of the pull request go into draft_changes, not into the patch. ` +
  `Keep the tone and the line width of the files. Test the patch: ruff check and ruff format --check, every script loads, make.py --help and view.py --help of the animals that it touches; where it changes code that runs, the same result before and after on a small input. Order the confirmed findings by how much they matter.\n\n${JSON.stringify(all)}`, { label: 'verify all', phase: 'Verify', schema: VERIFIED })
return { ...(v || { unverified: all }), ...rest }
