"""Write the arguments of the last review of the Stegosaurus: python stegosaurus_review_args.py COMMIT BUILD_FOLDER."""
import json
import sys

S = "/tmp/claude-0/s/175075497205/scratchpad"
commit, build = sys.argv[1], sys.argv[2]
args = {
    "key": "stegosaurus",
    "folder": "stegosaurus_stenops",
    "name": "Stegosaurus stenops",
    "commit": commit,
    "lenses": ["change", "files"],
    "build": f"{build}/build/stegosaurus_stenops holds what each step made (form.npz, skin.npz, textures, rig.npz, walk.npz, bones.xml, "
    "animal.blend). The finished files are the committed ones in stegosaurus_stenops/ (git lfs pull is not needed: they lie unpacked in the "
    "working tree, read them there)",
    "tries": "(1) the height of one large plate in `plates` 10 percent larger; (2) `sown` 0 in both regions of the bony grains; "
    "(3) the main color of the hide and that of the plates (`skin` with --size 0.25 and --only); (4) the stride and the speed of the walk "
    "within the range that `movement` names; (5) one angle of the pose `feeding`; (6) `mouth.opens` 5 degrees; "
    "and (7) one senseless value, for example a plate with a negative height: does the build say what is wrong",
    "notes": "Known and accepted: the weak points in the guide and in "
    f"{S}/notes/stegosaurus_facts.md and {S}/notes/stegosaurus_rig_final.md; three readers went through all scripts before this build, "
    f"their confirmed findings are worked in (list: {S}/review/stegosaurus/code/verified.json). Afterwards the notes and docstrings were corrected and checked against the sources, which changed no number that a script reads. The front page, the changelog and the version number "
    "of the new animals are added with the release and are missing on purpose. The folder wip/ is removed before the pull request.",
}
with open(f"{S}/next/stegosaurus_review_args.json", "w") as f:
    json.dump(args, f, indent=1)
print(json.dumps(args, indent=1)[:600])
