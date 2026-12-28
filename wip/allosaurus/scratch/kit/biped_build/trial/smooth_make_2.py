"""smooth_make_2.py FOLDER WIDTH [SOFT]: the present code with its soft reach, and the pitch spread over WIDTH of the step as well."""
import shutil, sys
from pathlib import Path
S = Path("/tmp/claude-0/s/175075497205/scratchpad")
folder, width, soft = Path(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 0.04
shutil.rmtree(folder, ignore_errors=True); folder.mkdir(parents=True)
shutil.copytree(S / "kit/biped/tools/sculptkit", folder / "sculptkit")
p = folder / "sculptkit/biped.py"; s = p.read_text()
old = s[s.index("    found = np.where((gap <= 0).any(1)"):s.index("    # Before all this the root may also lie")]
new = f'''    least = pitch[np.where((gap <= 0).any(1), (gap <= 0).argmax(1), gap.argmin(1))]
    half = max(int(spread * len(path) / 2), 1)
    window = np.hanning(2 * half + 1)[1:-1] if half > 1 else np.ones(1)
    least = np.convolve(np.pad(least, len(window) // 2, mode="edge"), window / window.sum(), mode="valid")
    rolled, up = walk.Sole(skin, middle)(least)
    ahead, down = middle[0] + rolled - goal[:, 0], goal[:, 1] - up
    slope = np.where(np.hypot(ahead, down) < long, np.arcsin(np.clip(down / long, -1, 1)), np.arctan2(down, ahead))
'''
s = s.replace(old, new).replace("pitch[found]])", "least])").replace("def _held(path, start, middle, skin):", "def _held(path, start, middle, skin, spread):")
s = s.replace("[up[0] - _turned(way, low)[1], low", "[walk.Sole(skin, middle)(0)[1] - _turned(way, low)[1], low")
s = s.replace("start, middle, skin[last]).T", f"start, middle, skin[last], {width} / (1 - c['roots'][0])).T")
keep = round(1 - soft, 3)
s = s.replace("reach - 0.96, 0)", f"reach - {keep}, 0)").replace("last - 0.04 * (1 - np.exp(-last / 0.04))", f"last - {soft} * (1 - np.exp(-last / {soft}))")
assert f"{width} / (1 -" in s and f"- {keep}, 0)" in s
p.write_text(s)
