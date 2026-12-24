# What the callers of the kit need when my working copy (S/steps/repo) goes in

- `rig.owners()` returns one array, no longer a pair: velociraptor check.py (`owners(...)[0]`), triceratops rigging.py (`rig.owners(...)[0]`).
- `pattern.scatter()` returns (points, widths): velociraptor coat.py (3x), bare.py (2x), pokes.py if it uses it.
- `atlas.pixels()` instead of `charts.pixels()`: octopus done; triceratops skin.py and charts.py (there it returns also half the area).
- `atlas.unwrap()` takes the mean density of a chart by itself: velociraptor skin.py hide_charts (last three lines), octopus done.
- `pattern.mix()` takes a plain number: triceratops colors.py, hide.py, accents.py, lining.py (`np.full(1, 0.75)`), velociraptor bare.py (`np.full(len(coat), 0.30)`).
- `pattern.plates` leaves the kit when the Velociraptor's own `_plates` in bare.py takes its place.
- `build.whole_skin()`: octopus and triceratops make.py done.
- `rigging.loaded(form, bones)` in the Velociraptor instead of masses() + loaded().
- stage.py of all three: `studio.math`, `studio.terrain`, `pattern.flat`; octopus `_mesh`, triceratops figure._put, velociraptor finish() -> `atlas.make_mesh(uv=, normals=)`.
