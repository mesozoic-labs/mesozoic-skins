export const meta = {
  name: 'finish-two-legged-kit',
  description: 'Finish the check of the shared sculpting kit for two-legged animals, let a foot land softly, and prove that the finished animals stay as they are',
  phases: [
    { title: 'Build', detail: 'soft landing, and the rest of the second reading' },
    { title: 'Verify', detail: 'a fresh pair of eyes on both changes together' },
    { title: 'Fix', detail: 'correct what is found' },
  ],
}

const S = '/tmp/claude-0/s/175075497205/scratchpad'
const REPORT = {
  type: 'object',
  properties: {
    finished: { type: 'boolean', description: 'true only if every goal is reached or the remaining gap is explained with numbers' },
    summary: { type: 'string' },
    patch: { type: 'string', description: 'absolute path of the patch against commit 2947512, or empty' },
    measured: { type: 'string', description: 'before and after, side by side, each from a run' },
    same: { type: 'array', items: { type: 'string' }, description: 'proofs that finished animals stay the same: command and result' },
    use: { type: 'string', description: 'what the maker of the next animal has to know: names, values that ran, traps' },
    problems: { type: 'array', items: { type: 'string' } },
    pictures: { type: 'array', items: { type: 'string' } },
  },
  required: ['finished', 'summary', 'patch', 'measured', 'same', 'use', 'problems', 'pictures'],
}
const VERDICT = {
  type: 'object',
  properties: {
    ready: { type: 'boolean', description: 'true if the combined patch can go into the repository as it is' },
    findings: { type: 'array', items: { type: 'object', properties: {
      severity: { type: 'string', enum: ['blocker', 'major', 'minor'] }, where: { type: 'string' }, problem: { type: 'string' }, proof: { type: 'string' }, fix: { type: 'string' } },
      required: ['severity', 'where', 'problem', 'proof', 'fix'] } },
    patch: { type: 'string', description: 'absolute path of the combined patch against 2947512' },
    checked: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['ready', 'findings', 'patch', 'checked', 'not_checked'],
}

const COMMON = `S = ${S}. The repository /home/user/mesozoic-skins holds life-size, evidence-based Blender models of extinct animals that are built by scripts. What the animals share is the kit in tools/sculptkit/ (read its README.md first). ` +
`Commit 2947512 holds the newest state; the commit "Give the shared kit what an animal on two legs needs" in it added biped.py, claws.py, eyes.py and more for the next animal, Allosaurus fragilis (1.23 tonnes, hips 1.70 m high, stands on its toes). ` +
`A second reader had begun to check that commit and was stopped. Read their notes completely: S/kit/biped_build/second/HANDOFF.md. Their tools lie beside it, the trials of the kit's author in S/kit/biped_build/trial (they run with \`KIT=<tree>/tools\`), and how the next animal is to use the kit in S/next/allosaurus_kit.md.

Rules:
- Python: S/venv/bin/python (bpy 5.2, mujoco 3.10, numba, numpy, scipy, scikit-image). Lint: S/labs-venv/bin/ruff check and ruff format --check with the repository's ruff.toml. MUJOCO_GL=egl, PYTHONDONTWRITEBYTECODE=1.
- The machine has 4 cores and about 15 GB for six workers: nice -n 10, NUMBA_NUM_THREADS=2, OMP_NUM_THREADS=2, OPENBLAS_NUM_THREADS=1. What needs more than 1.5 GB goes through S/scripts/heavy.sh COMMAND. Commands of more than 9 minutes run in the background with a log. A script that measures finishes in about a minute where it can.
- Write only in your own tree and your own scratch folder. Never touch /home/user/mesozoic-skins itself, S/kit/biped*, S/evidence or another tree. No git command that changes anything apart from \`git add -N\` and \`git diff\` in your own tree. Do not start other agents.
- **The finished animals must not change.** The proof is a bit-exact comparison with an EMPTY NUMBA_CACHE_DIR for each tree: S/kit/biped_build/second/same.py and check_builds.sh show how the last reader did it, S/steps/same_blend.py compares .blend files. A new behavior is therefore a new number of the animal's table with today's behavior as its default.
- Style of the kit: short docstrings that say why, plain English, American spelling, lines up to 120, no environment switches, no leftovers of the search. Every number that an animal gives is described in the docstring of its module.
- Look at every picture that you render (Read tool).
- Your final message is data for the coordinator: exact and brief.`

phase('Build')
const [soft, reader] = await parallel([
  () => agent(`${COMMON}

YOUR PART: how softly a foot lands. Your tree: ${S}/kit/soft (a detached worktree at 2947512). Your scratch folder: ${S}/kit/soft_build.

The problem, measured by the last reader with second/soft.py: with the numbers recommended for the Allosaurus the joint of the toes goes 137 and 101 mm in the last two pictures before it stands (24 pictures a second; the body goes 55 mm in a picture), and then stops dead. The knee changes its step by 9 to 11 degrees from one picture to the next there. The evidence (evidence.json of the animal, recommendation.walk, table hind_leg) lets the foot come in with 207, 107, 23 mm and says that it reaches the ground with almost no speed against it, as in living birds and elephants, whose foot is already moving backward against the body when it touches.
The last reader tried to let "lag" close at the landing: the foot then slows down ahead but comes down steeper (150 mm above the ground one picture before instead of 107), so the jump in the knee stays. My reading of it: a landing is soft when both ways end together, the way ahead AND the way down, one to two pictures before the load comes on. So the joint of the toes needs an envelope in both directions that closes toward its print, or the search for the softest swing needs a price for the speed of the foot against the ground in its last pictures. Then the joints already move at the landing as they go on to move while the foot stands (hips going ahead over a resting foot), and the knee has nothing to jump over. That is my idea, not an order: find what works.

Goals, with the numbers recommended for this animal (S/kit/biped_build/trial/walks.py, table.py, evidence_walk.py: the rough animal; second/stick.py: a stick animal of 1.6 t):
1. In the last picture before the landing the joint of the toes goes at most 35 mm ahead and 25 mm down, in the one before at most 120 mm ahead.
2. No joint of the leg changes its step by more than 6 degrees from one picture to the next within two pictures of a landing, and no more than today where the foot leaves the ground. If that cannot be reached, show with numbers what stands against it and give the best compromise.
3. In the air the legs still pass at least 60 mm apart (passing.py), the sole clears the ground as asked, nothing slides on the ground, no joint at its limit, largest step of the knee at most 14 and of the ankle at most 17 degrees.
4. It works for both models and for neighboring numbers (stride 1.8 to 2.4 m, 34 to 48 pictures, time on the ground 0.65 to 0.75), not for one lucky set.
5. The walks of Triceratops and Stegosaurus come out bit for bit as before, because their tables do not give the new number. (Their kit code is walk.py too.)
6. The time for one walk does not double.
You may also change a recommended number of the Allosaurus walk within the ranges of the evidence (time on the ground 0.65 to 0.78, stride 1.8 to 2.4 m, 1.4 to 2.2 s), if that is what helps, and say so.
Look at the walk itself: a contact sheet of the rough animal from the side, eight pictures round a landing, and the plots of knee and ankle over a stride before and after.
Deliver: the change in walk.py / biped.py with its docstring, S/kit/soft.patch (git diff against 2947512), and an addition to the notes for the rigger as text in "use".`, { label: 'soft landing', phase: 'Build', schema: REPORT }),

  () => agent(`${COMMON}

YOUR PART: finish the second reading of the commit "Give the shared kit what an animal on two legs needs" (\`git show 633ed33\`), without the landing of the foot, which another helper works on in walk.py and biped.py: do not edit these two files, report what you find in them. Your tree: ${S}/kit/second_read (a detached worktree at 2947512). Your scratch folder: ${S}/kit/second_read_build.

1. What the last reader has done is in their notes. Not reported yet: claws.py, eyes.py, folding.py and creases.py, plants.py, joints.py, layout.py, patches.py, mesh.py, limbs.py as far as the commit changed them, and the new passage of the README. Read every changed line. For each docstring that promises something, build a small case that would show it wrong (a claw with a strong hook, an eye much smaller than its socket, a crease that meets another one, a joint outside the skin, a plant of extreme size, an empty table, mirrored sides). Look at the results in pictures.
2. Put the quick search of S/kit/biped_build/trial/large_quick.py into scales.large (same result to the last digit, time that grows with the number and not with its square). Prove it on the skins of Triceratops and Stegosaurus: their large scales come out bit for bit as before (you need not lay the whole skin for that: call the step that sows the large scales with their own form.npz; their built forms lie in S/kit/biped_build/last_trike, last_stego and full_*).
3. Memory: all scales of this animal at true size are 1.44 million and take 3.7 GB before any picture (S/next/allosaurus_kit.md, "Limits and costs"). Measure where layout.lay and what follows it take memory. If a simple change of fewer than about 40 lines (smaller number types, work in pieces) brings it below 2 GB with the same result for the finished animals, make it. If not, leave it and say what it would take.
4. Correct what you find wrong, in the style of the kit, as small as possible.
Deliver: S/kit/second_read.patch (git diff against 2947512), the list of what you checked and how, and what you found in walk.py or biped.py for the other helper as "problems".`, { label: 'second reading', phase: 'Build', schema: REPORT }),
])
log(`landing: ${soft ? soft.summary.slice(0, 160) : 'no report'} | reading: ${reader ? reader.summary.slice(0, 160) : 'no report'}`)

let verdict = null, fix = null
for (let round = 1; round <= 2; round++) {
  verdict = await agent(`${COMMON}

YOU ARE THE INDEPENDENT CHECK, round ${round}. You have not worked on this. Two helpers changed the kit; put both changes together in a tree of your own (copy ${S}/kit/soft to ${S}/kit/together with cp -a if it does not exist, set its files back to 2947512 by \`git show 2947512:PATH > PATH\`, then \`git apply\` the patches; it is a worktree of the same repository, so never commit there) and write the combined patch to S/kit/together.patch.
Their reports:
### soft landing
${JSON.stringify(soft)}
### second reading
${JSON.stringify(reader)}
${fix ? `### corrections after the last round\n${JSON.stringify(fix)}` : ''}

Try to prove them wrong:
1. Read every changed line. Is the code as simple as it can be, do the docstrings say what is true, are the new numbers described where the other numbers are, is anything left over from the search?
2. Build your own cases: other strides, times, weights and leg lengths for the walk (measure the last steps before each landing, the changes of step of every joint, sliding, clearance, distance between the legs), a walk of an animal on four legs with the new number, extreme inputs for scales, claws and eyes.
3. The finished animals: from the combined tree build with empty caches the walk of Triceratops and of Stegosaurus, the form of the Velociraptor (it uses claws, eyes or limbs of the kit), and one skin at \`--size 0.25\`, and compare them bit for bit with the same steps of the untouched commit 2947512. Say which steps you compared.
4. Look at the rough Allosaurus walking (S/kit/biped_build/trial/walks.py with KIT set to your tree): a contact sheet from the side round a landing and one from the front. Does it land like a heavy animal, does anything jerk, stamp, hover or slide?
5. Lint, format, \`make.py --help\` of all animals.
Report only what you can prove.`, { label: `check ${round}`, phase: 'Verify', schema: VERDICT })
  log(`check ${round}: ${verdict ? (verdict.ready ? 'ready' : verdict.findings.length + ' findings') : 'no report'}`)
  if (!verdict || verdict.ready && !verdict.findings.length || round === 2) break
  fix = await agent(`${COMMON}

Two changes of the kit were put together in ${S}/kit/together (combined patch ${verdict.patch}) and checked independently. Work through these findings: check each one yourself first, correct every one that is true, say why if one is wrong. Your tree is ${S}/kit/together, your scratch folder ${S}/kit/together_build. Rerun what your corrections can touch, the bit-exact comparison of the finished animals included, and write S/kit/together.patch again (git diff against 2947512).
Findings:
${JSON.stringify(verdict.findings)}
Reports of the makers:
${JSON.stringify({ soft, reader })}`, { label: 'corrections', phase: 'Fix', schema: REPORT })
}
return { soft, reader, verdict, fix }