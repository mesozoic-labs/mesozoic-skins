"""Give the animals and the releases their numbers.

    python tools/release.py            # show the version of every animal and check it
    python tools/release.py 0.3.0      # prepare release 0.3.0
    python tools/release.py --publish  # publish it on GitHub, which .github/workflows/release.yml does on main

An animal's version is the number of the release that last changed it. It stands in its adult.xml and in the table of
README.md. Its scripts and its guide do not count, only what Blender, MuJoCo and the website load.

To prepare a release, the tool gives its number to every animal that differs from the last release, and puts it above
the unreleased entries of the changelog. If something changes after that, or the release comes out on a later day, run
it again with the same number. A script that builds an animal writes an adult.xml without a version, and this tool puts
it back.

It needs git, and to publish also gh, signed in to GitHub. It first fetches the tags of all releases.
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
HEADING = re.compile(rf"^## \[(Unreleased|{NUMBER})\](.*)\n", re.MULTILINE)
VERSION = re.compile(r'^ *<custom><text name="version" data="([^"]*)"/></custom>\n', re.MULTILINE)


def git(*arguments):
    done = subprocess.run(["git", *arguments], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        sys.exit(f"git {arguments[0]} failed: {done.stderr.strip()}")
    return done.stdout


def fetch():
    """Get the tags of all releases and the commits up to them. Many clones have only a part of both."""
    missing = ["--unshallow"] if git("rev-parse", "--is-shallow-repository").strip() == "true" else []
    subprocess.run(["git", "fetch", "--quiet", "--tags", *missing], cwd=ROOT)


def read(path):
    return path.read_text(encoding="utf-8")


def save(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")


def order(number):
    return tuple(map(int, number.split(".")))


def releases(*which):
    """The numbers of all releases, or with --merged of those that this checkout contains."""
    return [tag for tag in git("tag", *which).split() if re.fullmatch(NUMBER, tag)]


def entries(changelog):
    """What stands in a changelog below each number, and below Unreleased."""
    _, *parts = HEADING.split(changelog)
    found = {"Unreleased": ""}
    for name, text in zip(parts[::3], parts[2::3]):
        found[name] = found.get(name, "") + text
    return found


def old(changelog, coming=None):
    """How many entries a changelog has below all numbers but the one that is coming."""
    past = [text for name, text in entries(changelog).items() if name not in ("Unreleased", coming)]
    return len(re.findall("^- ", "\n".join(past), re.MULTILINE))


def newest():
    """The highest number in the changelog."""
    return max((name for name in entries(read(CHANGELOG)) if name != "Unreleased"), key=order, default=None)


def animals():
    return sorted(path.parent.name for path in ROOT.glob("*/adult.xml"))


def kept(animal, last):
    """The version that an animal keeps because it is the same as in the last release. None if it needs a new one."""
    model = f"{animal}/adult.xml"
    others = [animal, *(f":!{animal}/{name}" for name in ("adult.xml", "sculpt", "view.py"))]
    if last is None or not git("ls-tree", last, model) or git("diff", "--name-only", last, "--", *others):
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


def prepare(number, last):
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
    before = newest()
    if number != before:
        if before and before not in releases():
            sys.exit(f"{before} is not out yet. Use it again, or first change it to {number} in CHANGELOG.md.")
        if number in releases() or (last and order(number) < order(last)):
            sys.exit(f"{number} is taken or lower than that of the last release, {last}. Choose a higher number.")
        text = read(CHANGELOG)
        if not entries(text)["Unreleased"].strip():
            sys.exit("First write in CHANGELOG.md what has changed, below the line ## [Unreleased].")
        heading = rf"## [Unreleased]\n\n## [{number}] - {datetime.date.today()}\1\n"
        save(CHANGELOG, re.sub(r"^## \[Unreleased\](.*)\n", heading, text, count=1, flags=re.MULTILINE))
    elif number not in releases():  # Prepared before, and out today at the earliest.
        heading = rf"^(## \[{re.escape(number)}\] - )\d{{4}}-\d\d-\d\d"
        save(CHANGELOG, re.sub(heading, rf"\g<1>{datetime.date.today()}", read(CHANGELOG), count=1, flags=re.MULTILINE))
    for animal, version in versions.items():
        mark(animal, version or number)


def check(last, coming):
    """Show every animal's version, and stop if one is wrong. coming is the release in preparation, if there is one."""
    wrong = []
    if coming in releases():
        wrong.append(f"Release {coming} is out already, without these changes. Merge main and use a higher number.")
    elif coming and entries(read(CHANGELOG))["Unreleased"].strip():
        wrong.append(f"In CHANGELOG.md, move the entries below [Unreleased] to [{coming}], which is not out yet.")
    # When two pull requests meet, git can put a new entry below a release that is out.
    if last and old(read(CHANGELOG), coming) > old(git("show", f"{last}:CHANGELOG.md")):
        wrong.append(f"CHANGELOG.md has a new entry below an old number. Move it to [{coming or 'Unreleased'}].")
    for animal in animals():
        version, note = kept(animal, last), ""
        if version is None:
            version, note = coming, f"changed since {last}" if last and git("ls-tree", last, animal) else "new"
        print(f"{animal:<28}{version or '?':<9}{note}".rstrip())
        model, table = VERSION.findall(read(ROOT / animal / "adult.xml")), row(animal).findall(read(FRONT_PAGE))
        if version is None:
            wrong.append(f"{animal} needs a new version: python tools/release.py NUMBER")
        elif model != [version] or {cell for _, cell in table} != {version}:
            again = coming or last
            wrong.append(f"{animal} needs its version in adult.xml and in README.md: python tools/release.py {again}")
    if wrong:
        sys.exit("\n".join(["", *wrong]))


def publish(number):
    """Publish a release with its part of the changelog as the text."""
    merged = "origin/main" in git("branch", "-r", "--contains", "HEAD", "--format=%(refname:short)").split()
    if not merged or git("status", "--porcelain"):
        sys.exit("Only what is committed and merged into main gets published.")
    text, commit = entries(read(CHANGELOG))[number].strip(), git("rev-parse", "HEAD").strip()
    command = ["gh", "release", "create", number, "--title", number, "--target", commit, "--notes-file", "-"]
    subprocess.run(command, cwd=ROOT, input=text, text=True, encoding="utf-8", check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("number", nargs="?", help="the release to prepare, such as 0.2.0")
    parser.add_argument("--publish", action="store_true", help="publish the newest release of the changelog")
    options = parser.parse_args()
    fetch()
    merging = (ROOT / git("rev-parse", "--git-path", "MERGE_HEAD").strip()).exists()
    heads = ["--merged", "HEAD", "--merged", "MERGE_HEAD"] if merging else ["--merged", "HEAD"]
    last = max(releases(*heads), key=order, default=None)
    if options.number:
        prepare(options.number, last)
    number = newest()
    coming = number if number and (last is None or order(number) > order(last)) else None
    check(last, coming)
    if options.publish and coming:
        publish(coming)
    elif options.publish:
        print("\nEverything is published already.")
    elif options.number and coming:
        print(f"\nRelease {coming} is ready. Commit it and merge it into main, and GitHub publishes it.")


if __name__ == "__main__":
    main()
