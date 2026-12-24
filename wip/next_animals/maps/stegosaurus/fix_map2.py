from pathlib import Path
p = Path("/tmp/claude-0/s/175075497205/scratchpad/maps/stegosaurus/MAP.md")
s = p.read_text()
def fix(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)

fix("The sideways balance decides the motor size, not the knee.", "The sideways balance asks slightly more of the hind motors than the knee does.")
fix("Plates 1 to 4 are 2.2 to 3.7 times as long as measured, 5 and 6 are 2.6 times as high. A horn cover would add something, but the project does not claim one.",
    "Plates 1 to 4 are 2.2 to 3.7 times as long as measured, 5 and 6 are 2.6 times as high. A horn cover would add something, but the project does not claim one. So the sentence \"The skull, long bones and armour dimensions come from the associated skeleton\" (README:25) does not hold for the front plates.")
fix("| must agree within 1 mm (`W/tests/specimen_models.test.mjs:30-49`) |", "| shown by the 3D explorer (`W/src/components/SpecimenExplorer/index.tsx:4`, `:42`); must agree within 1 mm (`W/tests/specimen_models.test.mjs:30-49`) |")
fix("`labs-data.json` and `linked_from_labs`: the animal does not occur in them.", "`labs-data.json` and `W/tests/built/linked_from_labs.test.mjs`: the animal does not occur in them.")
fix("Run them from the root of the correction's tree. `PY` = the Python of that tree, `export MUJOCO_GL=egl`.",
    "Run them from the root of the correction's tree. `PY` = the Python of that tree (`venvs/stego/bin/python`, see the top; it also has `ruff` and `mypy`), `SITE` = its website tree, `export MUJOCO_GL=egl`.")
fix("and `npm run test:a11y` (port 4173, one at a time) |", "and `CI=true CHROMIUM_PATH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome npm run test:a11y -- --grep-invert @scan` (port 4173, one at a time); the last two are copied from `labs/COMMON.md`, I did not run them |")
fix('''Code for limits tied to the rest bend (replaces `limbs.py:314`; with 0.053 and 0.318 it gives today's numbers):

```python
rest = abs(angles[0] - angles[1])            # rad from a straight leg, angles from :290
limit = (-1.5, rest - STOP) if fore else (STOP - rest, 1.6)
```''', '''Code for limits tied to the rest bend, so that they keep their meaning when the resting pose changes (in place of `limbs.py:314`; tried on a copy, it gives today's four numbers to 0.0003 rad):

```python
rest = abs(angles[0] - angles[1])  # how far the knee or elbow is from straight at rest; angles from :290
limit = (rest - 2.053, rest - 0.053) if fore else (0.318 - rest, 2.418 - rest)
```

In words: today the elbow moves from 3 to 118 deg away from straight and the knee from 18 to 139 deg. For straighter hind legs 0.318 must become smaller (set C in 7.5 rests at 0.267).''')
fix("### 7.3 The trial you asked for: thigh and shin scaled", "### 7.3 The requested trial: thigh and shin scaled")
fix("With a knee stop 1.5 or 3 deg short of straight it needs settle 0.07 (or advance 0.04).", "With a knee stop 1.5 deg short of straight it needs settle 0.07 or advance 0.04; with a stop 3 deg short, settle 0.07 passes.")
fix("Run `reach.py`, build, validate. This is half an hour with the present scripts and tells at once whether the walk needs more than `settle`.",
    "Run `reach.py`, build, validate: about 7 s per try, and it tells at once whether the walk needs more than `settle`.")
fix("(import `ROOT_HEIGHT` in `axial.py` and `build.py`; the output stays the same)", "(import `ROOT_HEIGHT` from `limbs.py` in `axial.py` and `build.py`; tried on a copy, both files stay byte for byte the same)")
fix("- The live viewer (`python -m examples.stegosaurus_stenops`): no display here. I read its code.", "- The live viewer (`python -m examples.stegosaurus_stenops`): no display here. I read its code.\n- A body with another trunk, neck or tail outline: my trials changed legs, places, masses and walk constants, never the tables of `axial.py`.")
p.write_text(s)
print(len(s), s.count("\n"))
