"""Is a failure of T/test_demo_skin.py::test_a_pack_changes_the_skin_and_not_the_physics a real skin difference,
or only two rows that change places in its sorted table?  PYTHONPATH=TREE python demo_skin_rows.py"""
import tempfile
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import environments
from environments.shared.tests import test_demo_skin as t

with tempfile.TemporaryDirectory() as d:
    t._write_pack(t.PLAIN_MODEL_ID, Path(d))
    model, dressed = t._model(t.PLAIN_MODEL_ID), t.load_model_with_skin(t.PLAIN_MODEL_ID, Path(d))
    pose = model.qpos0.copy()
    lim = np.flatnonzero(model.jnt_limited)
    pose[model.jnt_qposadr[lim]] = model.jnt_range[lim] @ [0.25, 0.75]
    a, b = t._look(dressed, pose), t._look(model, pose)
rows = np.flatnonzero(np.abs(a - b).max(axis=1) > 2e-4)
gap = max(cKDTree(b).query(a)[0].max(), cKDTree(a).query(b)[0].max())
print(environments.__path__[0])
print(f"  {len(rows)} of {len(a)} rows differ in the sorted tables; largest distance of any row to its nearest partner: {gap:.2e}")
