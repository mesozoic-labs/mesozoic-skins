"""smooth_make.py FOLDER WIDTH: a copy of the kit whose side toes have their pitch spread over WIDTH of the step."""
import shutil, sys
from pathlib import Path
S = Path("/tmp/claude-0/s/175075497205/scratchpad")
folder, width = Path(sys.argv[1]), float(sys.argv[2])
shutil.rmtree(folder, ignore_errors=True); folder.mkdir(parents=True)
shutil.copytree(S / "kit/biped/tools/sculptkit", folder / "sculptkit")
p = folder / "sculptkit/biped.py"; s = p.read_text()
a, b = s.index("def _held("), s.index("class Foot:")
new = '''def _held(path, start, middle, skin, spread):
    way, pitch = (middle - start)[[0, 2]], np.deg2rad(np.arange(0, 80, 0.05))
    long, sole = np.hypot(*way), walk.Sole(skin, middle)
    rolled, up = sole(pitch)
    gap = np.hypot(middle[0] + rolled - path[:, :1], up - path[:, 1:]) - long
    least = pitch[np.where((gap <= 0).any(1), (gap <= 0).argmax(1), gap.argmin(1))]
    half = max(int(spread * len(path) / 2), 1)
    window = np.hanning(2 * half + 1)[1:-1] if half > 1 else np.ones(1)
    least = np.convolve(np.pad(least, len(window) // 2, mode="edge"), window / window.sum(), mode="valid")
    rolled, up = sole(least)
    ahead, down = middle[0] + rolled - path[:, 0], path[:, 1] - up
    slope = np.where(np.hypot(ahead, down) < long, np.arcsin(np.clip(down / long, -1, 1)), np.arctan2(down, ahead))
    low = np.deg2rad(np.arange(-30, 0))
    rows = np.column_stack([path[:, 1], slope - np.arctan2(-way[1], way[0]), least])
    rows = np.vstack([np.column_stack([sole(0)[1] - _turned(way, low)[1], low, 0 * low]), rows])
    rows[:, 0] = np.maximum.accumulate(rows[:, 0])
    return rows


'''
s = s[:a] + new + s[b:]
s = s.replace("start, middle, skin[last]).T", f"start, middle, skin[last], {width} / (1 - c['roots'][0])).T")
assert f"{width} / (1 -" in s
p.write_text(s)
