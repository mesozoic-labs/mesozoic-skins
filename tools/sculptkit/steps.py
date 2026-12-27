"""What the scripts of every animal share: the command line, the arrays of earlier steps and the seconds a step takes."""

import argparse
import sys
import time
from pathlib import Path

import numpy as np


def load(file):
    """All arrays that an earlier step has saved."""
    if not file.exists():
        sys.exit(f"{file} is missing. Run the steps in the order that --help lists.")
    with np.load(file) as archive:
        return {name: archive[name] for name in archive.files}


def paint(skin, options, say):
    """The step skin. skin is the animal's module with a function paint(). Returns the arrays it has painted."""
    form, file, kept = options.out / "form.npz", options.out / "skin.npz", {}
    shape = load(form)
    if options.only:
        # The meshes that are not painted again keep what they have.
        if not file.exists() or file.stat().st_mtime < form.stat().st_mtime:
            sys.exit("--only keeps the paint of the other meshes, and this shape has none yet. Paint all of them once.")
        kept = load(file)
    painted = skin.paint(shape, options.out, options.size, options.only, say=say)
    np.savez(file, **(kept | painted))
    return painted


def folder(text):
    """The command line of a script that needs only the folder of a build. text is its help."""
    parser = argparse.ArgumentParser(description=text, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path, help="the folder of the build")
    return parser.parse_args().out


def run(text, steps, meshes):
    """The command line of make.py. text is its help.

    steps are functions of the options and of say(), which prints a line with the seconds since the start in front.
    meshes are the names that --only takes.
    """
    parser = argparse.ArgumentParser(description=text, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=steps)
    parser.add_argument("out", type=Path, help="the folder for all files of the build")
    parser.add_argument("pack", type=Path, nargs="?", help="for the step model: the folder that export_skin.py wrote")
    text = "for the step skin: 0.5 halves the images on each side"
    parser.add_argument("--size", type=float, default=1.0, choices=(0.25, 0.5, 1.0), help=text)
    text = f"for the step skin: paint only these again: {', '.join(meshes)}"
    parser.add_argument("--only", nargs="+", choices=meshes, metavar="MESH", help=text)
    options, start = parser.parse_args(), time.time()

    def say(line):
        print(f"{time.time() - start:5.0f} s  {line}", flush=True)

    if options.step == "model" and options.pack is None:
        parser.error("Which skin pack? python make.py model OUT PACK")
    options.out.mkdir(parents=True, exist_ok=True)
    form, skin = options.out / "form.npz", options.out / "skin.npz"
    if options.step == "blend" and form.exists() and skin.exists() and skin.stat().st_mtime < form.stat().st_mtime:
        sys.exit("The paint in skin.npz is older than the shape in form.npz. Run the step skin first.")
    steps[options.step](options, say)
    say(f"{options.step} is done")
