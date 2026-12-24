"""Add the researchers' preliminary sucker table and fin outline to a rehearsal, drawn only. usage: rehearse_drawn.py CLONE a|b"""
import json, pathlib, sys
clone, how = pathlib.Path(sys.argv[1]), sys.argv[2]; mouth = 0.0 if how == "a" else 14.0
assert "scratchpad/maps/keuppia" in str(clone.resolve())
E = pathlib.Path("/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_fossils")
g, h = json.loads((E / "geo.json").read_text())["G"], json.loads((E / "geo2.json").read_text())
pos, dia = g["sucker_positions_row1"], g["sucker_diameters_row1"]; print(len(pos), "suckers per row")
SU = clone / "examples/keuppia_levante/surface.py"; s = SU.read_text()
def sub(old, new):
    global s
    assert s.count(old) == 1, old; s = s.replace(old, new)
sub("    distance = 6.0\n    while distance < length - 1.8:\n", f"    for place, wide in zip({pos}, {dia}):\n        distance = place - {mouth}\n        if distance < 1 or distance > length - 0.3:\n            continue\n")
sub("cup_radius = 0.50 * r", "cup_radius = 0.5 * wide"); sub("        distance += 1.50 * r + 0.60\n", "")
dx = -mouth
stations = [(-112 + dx, 14, 15, 1.6, 9.8), (-111.5 + dx, 20, 15, 1.5, 9.0), (-111 + dx, 26, 15, 1.1, 5.5), (-110 + dx, 32, 15, .6, 3.0), (-108.6 + dx, 36.5, 15, .2, .4)]
sub("\ndef add_integument(", "\ndef fins(builder):\n    for side, name in ((-1, 'right'), (1, 'left')):\n"
    f"        stations = [(x, side * y, z, thin, wide) for x, y, z, thin, wide in {stations}]\n"
    "        builder.tube(f'{name}_fin', 'mantle', stations, 'arm_crown', spokes=28, subdivisions=6)\n\n\ndef add_integument(")
sub("    funnel(builder)\n", "    funnel(builder)\n    fins(builder)\n"); SU.write_text(s)
