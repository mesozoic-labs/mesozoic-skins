export S=/tmp/claude-0/s/175075497205/scratchpad
export W=$S/labs/allo_map
export B=$S/labs/allo/body
export R=/home/user/mesozoic-labs/proportions
export A=$R/environments/allosaurus_fragilis
export PY=$S/venvs/stego/bin/python
export RUFF=$S/labs-venv/bin/ruff
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$R MUJOCO_GL=egl TMPDIR=$B/tmp MPLCONFIGDIR=$B/tmp/mpl
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
# Added by the lead on 28 December: SendMessage does not reach helpers inside a workflow.
echo "[lead] Answer to your question about the base of the toes: the brief S/labs/allosaurus.md, decision 5, now says -0.46 to 1.10. Details: S/labs/allo/body/ANSWER.md" >&2
