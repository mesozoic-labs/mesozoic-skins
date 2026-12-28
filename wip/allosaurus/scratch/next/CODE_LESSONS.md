# What independent readers found in the code of the Keuppia (27 December)

They changed values as a stranger would and read every file. The same readers come to your animal when it is finished. Go through your own files with this list first. Nothing here may change the finished shape by a single bit, except where you decide so and say it.

1. **A range in a note is a promise.** Six ranges in `adult.json` stopped the build or were cut off without a word. The usual cause: a grid, a box, a seam or a list of size classes with fixed numbers that fit today's value only. For every value with a range: does each end build?
   Try the ends on a coarse grid or on the one part, not with the whole form. Then derive the fixed number from the value, or narrow the range to what works and say why.
   Where a build must stop, let it stop at the start, before the long sculpting, with a message that names the value.
2. **A value that nobody reads, or that does less than its name says.** `adult.json` says at its top that every value shapes the animal unless its note says otherwise. They found a column that only counts for the mass, limits that another table replaces, a phase column that is ignored, a tip that stays where it is whatever the table says.
   Search each key: who reads it? Then use it, remove it, or say it in its note.
3. **The same number in two places.** The paint repeated the sizes of eye and mouth, the pieces of the trunk repeated the joints. Changing one moved only half of the animal. Take both from one place.
4. **A check that skips what is missing.** Where there is no skin at all, the distance is NaN, and `NaN > limit` is false: the missing piece passes. Every check has to fail on nothing.
5. **The locked reference copy in the .blend** must hold every mesh whose bone weights somebody may lose, eyes and hooves included. The front page promises that weights can be taken back from it.
6. **Defaults that hide a slip**: a list with three numbers where two are meant was accepted and moved another joint.
7. **Two things with one name** (`SKIN` in two files with different contents), comments that count wrongly, "the same" that points at another function, docstrings that name two values while four come back, a word like `coarse` that is offered but breaks.
8. **Made and never read**: local values, returned values, arguments with a default that the only call always gives. `ruff check --select F,B,ARG,ERA` finds part of them.
9. **Bare numbers without a word** at which a maintainer has to guess. One short comment is enough: what it is and what happens when it grows.
10. **Units.** "All lengths are millimeters" was false for the block "movement" (meters).
11. **What the guide says must be true of the code.** Read the sentences "change X in Y" and do each once.
