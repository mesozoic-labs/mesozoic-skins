"""measured.py NAME LOG COMMAND...: runs a command, its words into LOG, and says how it ended, how long and how large it was."""
import resource, subprocess, sys, time
name, log, *command = sys.argv[1:]
t0 = time.time()
with open(log, "w") as out:
    end = subprocess.run(command, stdout=out, stderr=subprocess.STDOUT).returncode
print(f"{name}: exit {end}, {time.time() - t0:.0f} s, {resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024:.0f} MB", flush=True)
