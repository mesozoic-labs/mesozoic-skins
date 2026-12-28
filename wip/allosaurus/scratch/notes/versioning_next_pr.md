# Versioning: what the next pull request of mesozoic-skins (Stegosaurus, Keuppia) has to do

1. The versioning is mesozoic-skins #3 (branch claude/skins-versioning, work copy S/versioning/tree). Merge only with the user's yes.
2. Once it is merged: look at the run of release.yml on main and at the release 0.1.0, `git fetch --tags`, merge main into my branch.
3. New rows in the first table of README.md, right under the other animals. The link must go to ANIMAL/sculpt/ and the last cell (Version) stays empty:
   | [*Stegosaurus stenops*](stegosaurus_stenops/sculpt/) | 5.7 m long, about 1.7 tonnes | One young adult, "Sophie" | |
   | [*Keuppia levante*](keuppia_levante/sculpt/), a small octopus | 32 cm long with its arms stretched out, about 0.2 kg | One squashed fossil that shows body and arms; its fins are a choice | |
   (Read the final numbers from the guides. "The sources of four life-size animals" becomes six, also in the changelog's words.)
4. CHANGELOG.md under [Unreleased], one line per entry, headings "### Added" and "### Changed":
   - *Stegosaurus stenops*, the size of the skeleton called Sophie: 5.7 m long, about 1.7 tonnes, with its walk.
   - *Keuppia levante*, a small octopus: 32 cm long with its arms stretched out, about 0.2 kg, with its swim.
   - `tools/sculptkit/` ... what is new for users; the Triceratops and the octopus use it too now, their finished files are the same.
   A title may stand behind the heading, as in mesozoic-labs; the tool moves it from [Unreleased] to the new number.
5. Last step before the pull request: `python tools/release.py 0.2.0`, then commit. The Triceratops and the octopus only get a new number if their finished files change (the kit moves only their scripts).
   Later changes in the same pull request: write them below the heading of 0.2.0, not under [Unreleased] (the check stops otherwise), and run the command again.
6. Comparisons of a rebuilt adult.xml with the committed one: the line <custom><text name="version" .../></custom> is not from the build.
7. The website's SOURCES.md can name versions instead of commits.
8. ruff.toml on my branch already names both new sculpt folders in src.

## Decision of 27 December, 21:30 UTC: no force push
The branch keeps its history. rebuild_branch.py (four clean commits, needs --force-with-lease) is NOT used: replacing commits
that are already on the remote needs an instruction, and there is none. Instead: normal commits on top (last review, finished
Stegosaurus files, `git rm -r wip`, front page and release 0.2.0), a normal push, and a squash merge, because the earlier
commits hold 10 MB of working notes (packed). The PR text says so.
