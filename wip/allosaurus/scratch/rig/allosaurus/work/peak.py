"""peak.py COMMAND ... : runs it and says how much memory and time it needed."""
import resource, subprocess, sys, time
t = time.time(); code = subprocess.call(sys.argv[1:]); u = resource.getrusage(resource.RUSAGE_CHILDREN); print(f"ended with {code} after {time.time() - t:.0f} s, {u.ru_utime:.0f} s of computing, most memory {u.ru_maxrss // 1024} MB")
