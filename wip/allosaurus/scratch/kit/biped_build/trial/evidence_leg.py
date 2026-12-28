"""The walk with the leg of the evidence: which strides and heights of the hips go together."""
import sys
import numpy as np
import stick
from variants import changed, judge
at, ends = stick._leg()
length = stick.THIGH + stick.SHANK + stick.FOOT
print(f"leg {length:.3f} m, root of the middle toe {at['toe_3'].round(3)}")
lean = [[0, -14], [0.15, -8], [0.45, 7], [0.66, 20], [0.84, 33], [1, 44]]
for name, stride, frames, down, hips in (("ev_24", 2.4, 48, 0.65, (1.46, 1.44, 1.42)), ("ev_21", 2.1, 42, 0.65, (1.52, 1.50, 1.48)),
                                         ("ev_20", 2.0, 40, 0.65, (1.55, 1.53, 1.51)), ("ev_18", 1.8, 38, 0.65, (1.58, 1.56, 1.54))):
    # The highest hips by the rule of thumb of the note.
    ahead = down * stride / 2 + 0.18 - 0.10
    rule = np.sqrt((0.97 * length) ** 2 - ahead**2) + at["toe_3"][2]
    print(f"{name}: rule of thumb: lands {ahead:.2f} m ahead, hips at most {rule:.2f} m")
    for hip in hips:
        c = changed(stride=stride, frames=frames, body__hip=hip, hind__lean=lean, hind__roots=[0.52, 1.10, 56])
        c["down"] = {"hind": down}
        if judge(f"{name}_{round(100 * hip)}", c):
            break
