"""rigstep.py OUT : make.py rig of the repository, and how much memory it needed at most. Start it in the folder sculpt/ of the animal."""
import resource, runpy, sys
sys.path.insert(0, "."); sys.argv = ["make.py", "rig", sys.argv[1]]
try: runpy.run_path("make.py", run_name="__main__")
finally: print("most memory", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, "MB")
