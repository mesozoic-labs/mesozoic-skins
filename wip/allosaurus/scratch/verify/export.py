"""export.py FILE.blend [ARGS...]: run tools/export_skin.py of the current folder on a file, with Blender as a Python module."""
import runpy
import sys

import bpy

bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
sys.argv = ["export_skin.py", "--", *sys.argv[2:]]
runpy.run_path("tools/export_skin.py", run_name="__main__")
