"""Give the animals and the releases their numbers.

    python tools/release.py            # show the version of every animal and check it
    python tools/release.py 0.2.0      # prepare release 0.2.0
    python tools/release.py --publish  # publish it on GitHub, which .github/workflows/release.yml does on main

An animal's version is the number of the release that last changed it. It stands in its adult.xml and in the table of
README.md. Its scripts and its guide do not count, only what Blender, MuJoCo and the website load.

To prepare a release, the tool gives its number to every animal that differs from the last release, and puts it above
the unreleased entries of the changelog. If something changes after that, run it again with the same number. A script
that builds an animal writes an adult.xml without a version, and this tool puts it back.

It needs git and the tags of all releases (git fetch --tags), and to publish also gh, signed in to GitHub.
"""

import argparse
import datetime
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANGELOG, FRONT_PAGE = ROOT / "CHANGELOG.md", ROOT / "README.md"
NUMBER = r"\d+\.\d+\.\d+"
UNRELEASED = re.compile(r"^## \[Unreleased\](.*)\n", re.MULTILINE)
HEADING = re.compile(rf"^## \[({NUMBER})\].*\n", re.MULTILINE)
VERSION = re.compile(r'^ *<custom><text name="version" data="([^"]*)"/></custom>\n', re.MULTILINE)


def git(*arguments):
    done = subprocess.run(["git", *arguments], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        sys.exit(f"git {arguments[0]} failed: {done.stderr.strip()}")
    return done.stdout


def read(path):
    return path.read_text(encoding="utf-8")


def save(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")


def order(number):
    return tuple(map(int, number.split(".")))


def releases(*which):
    """The numbers of all releases, or with --merged of those that this checkout contains. The newest comes last."""
    return sorted((tag for tag in git("tag", *which).split() if re.fullmatch(NUMBER, tag)), key=order)


def waiting():
    """The entries of the changelog that belong to no release yet."""
    text = read(CHANGELOG)
    start = UNRELEASED.search(text)
    return HEADING.split(text[start.end() :])[0].strip() if start else ""


def animals():
    return sorted(path.parent.name for path in ROOT.glob("*/adult.xml"))


def kept(animal, last):
    """The version that an animal keeps because it is the same as in the last release. None if it needs a new one."""
    model = f"{animal}/adult.xml"
    others = [animal, *(f":!{animal}/{name}" for name in ("adult.xml", "sculpt", "view.py"))]
    if last is None or not git("ls-tree", last, model):
        return None
    if git("diff", "--name-only", last, "--", *others) or git("ls-files", "-o", "--exclude-standard", "--", *others):
        return None
    before = git("show", f"{last}:{model}")
    version = VERSION.search(before)
    return version[1] if version and VERSION.sub("", before) == VERSION.sub("", read(ROOT / model)) else None


def row(animal):
    """Finds an animal's row in the table of the front page. Its last cell holds the version or is empty."""
    return re.compile(rf"^(\|.*\]\({animal}/sculpt/\).*\|) *({NUMBER}|) *\|$", re.MULTILINE)


def mark(animal, version):
    """Write an animal's version into its adult.xml and onto the front page."""
    model = ROOT / animal / "adult.xml"
    line = f'  <custom><text name="version" data="{version}"/></custom>\n'
    start, tag, rest = re.split(r"^(<mujoco\b.*>\n)", VERSION.sub("", read(model)), maxsplit=1, flags=re.MULTILINE)
    save(model, start + tag + line + rest)
    save(FRONT_PAGE, row(animal).sub(rf"\1 {version} |", read(FRONT_PAGE)))


def prepare(number, last, newest):
    """Number the animals that have changed, and the entries of the changelog that are not released yet."""
    if not re.fullmatch(NUMBER, number):
        sys.exit(f"{number} is not a number such as 0.2.0.")
    versions = {animal: kept(animal, last) for animal in animals()}
    if missing := [animal for animal in versions if not row(animal).search(read(FRONT_PAGE))]:
        sys.exit(
            f"In README.md, the first table needs a row for {', '.join(missing)}. "
            "It must link to ANIMAL/sculpt/ and end with an empty cell."
        )
    if number == last and None in versions.values():
        sys.exit(f"Release {last} is out, and an animal has changed since. Choose a higher number.")
    if number != newest:
        if newest and newest not in releases():
            sys.exit(
                f"The changelog's newest release, {newest}, has no tag. If it is out, run git fetch --tags. If not, "
                f"use {newest} again, or first change it to {number} in CHANGELOG.md."
            )
        if number in releases() or (last and order(number) < order(last)):
            sys.exit(f"{number} is taken or lower than that of the last release, {last}. Choose a higher number.")
        if not waiting():
            sys.exit("First write in CHANGELOG.md what has changed, below the line ## [Unreleased].")
        heading = rf"## [Unreleased]\n\n## [{number}] - {datetime.date.today()}\1\n"
        save(CHANGELOG, UNRELEASED.sub(heading, read(CHANGELOG), count=1))
    for animal, version in versions.items():
        mark(animal, version or number)


def check(last, coming):
    """Show every animal's version, and stop if one is wrong. coming is the release in preparation, if there is one."""
    wrong = []
    if coming in releases():
        wrong.append(f"Release {coming} is out already, without these changes. Merge main and use a higher number.")
    elif coming and waiting():
        wrong.append(f"Move the entries below [Unreleased] to [{coming}]. If that is out, run git fetch --tags.")
    for animal in animals():
        version, note = kept(animal, last), ""
        if version is None:
            version, note = coming, f"changed since {last}" if last and git("ls-tree", last, animal) else "new"
        print(f"{animal:<28}{version or '?':<9}{note}".rstrip())
        model, table = VERSION.search(read(ROOT / animal / "adult.xml")), row(animal).search(read(FRONT_PAGE))
        if version is None:
            wrong.append(f"{animal} needs a new version: python tools/release.py NUMBER")
        elif not model or not table or {model[1], table[2]} != {version}:
            again = coming or last
            wrong.append(f"{animal} needs its version in adult.xml and in README.md: python tools/release.py {again}")
    if wrong:
        sys.exit("\n".join(["", *wrong]))


def publish(number):
    """Publish a release with its part of the changelog as the text."""
    merged = "origin/main" in git("branch", "-r", "--contains", "HEAD", "--format=%(refname:short)").split()
    if not merged or git("status", "--porcelain"):
        sys.exit("Only what is committed and merged into main gets published.")
    entries, commit = HEADING.split(read(CHANGELOG))[2].strip(), git("rev-parse", "HEAD").strip()
    command = ["gh", "release", "create", number, "--title", number, "--target", commit, "--notes-file", "-"]
    subprocess.run(command, input=entries, text=True, encoding="utf-8", check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("number", nargs="?", help="the release to prepare, such as 0.2.0")
    parser.add_argument("--publish", action="store_true", help="publish the newest release of the changelog")
    options = parser.parse_args()
    last = max(releases("--merged"), key=order, default=None)
    if options.number:
        prepare(options.number, last, max(HEADING.findall(read(CHANGELOG)), key=order, default=None))
    newest = max(HEADING.findall(read(CHANGELOG)), key=order, default=None)
    coming = newest if newest and (last is None or order(newest) > order(last)) else None
    check(last, coming)
    if options.publish and coming:
        publish(coming)
    elif options.publish:
        print("\nEverything is published already.")
    elif options.number and coming:
        print(f"\nRelease {coming} is ready. Commit it and merge it into main, and GitHub publishes it.")


if __name__ == "__main__":
    main()
