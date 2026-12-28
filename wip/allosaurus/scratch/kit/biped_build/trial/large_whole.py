"""large_whole.py FORM.npz: how long the large scales of the whole rough animal take with large_quick.py."""
import contextlib, io, sys, time
import numpy as np
source = open("skin_trial.py").read()
sys.argv = [sys.argv[0], sys.argv[1], "/tmp/claude-0/s/175075497205/scratchpad/kit/biped_build/head_free"]
with contextlib.redirect_stdout(io.StringIO()):
    exec(source[: source.index("mosaic = layout.lay(")])
t0 = time.time()
out = large_quick.large(ground, skin, 12, 6.0, lambda place, width: np.zeros(len(place), bool))
print(f"{len(out[0]):,} large scales in {time.time() - t0:.1f} s")
