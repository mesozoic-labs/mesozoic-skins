# The second reader's check of the kit for two-legged animals: how far it came (stopped 28 December 2026, 06:01 UTC)

S = /tmp/claude-0/s/175075497205/scratchpad. The change under review is commit "Give the shared kit what an animal on two legs needs". The reader had not reported; this is read from their files and records.

**Looked at and in order**
- Every changed file was read. Lint passes, `make.py --help` runs for five animals, nothing refers to functions that were moved.
- With a comparison of their own (`same.py`, `check_builds.log`): Velociraptor 17 files and Stegosaurus 32 files the same as before; Triceratops 26 of 27, where `walk.npz` has one frame more than the older kept file and is the same as today's unchanged scripts give; Keuppia's form the same. The three `.blend` files hold the same.
- A stick animal written only from the descriptions in the code (`stick.py`, 1.6 t, stride 2.4 m in 2 s) walks: feet within 0.01 mm of their places, push within 3 mm of the load.

**Open: how softly a foot lands**
- The evidence says that the foot reaches the ground with almost no speed against it. Its own table gives, at 24 pictures a second, last steps of 207, 107 and 23 mm.
- The kit's walk with the recommended numbers: 137, 101, then 1 mm. The last step is 1.5 to 1.8 times what the body moves in a picture (Triceratops 0.6 to 1.15, Stegosaurus 0.64 to 0.74), and the knee changes its step by 11 degrees within one picture there.
- Cause: `lag` lets the foot stay behind its path in the air and is still open at the landing. `closing.patch` lets it close, with the variable CLOSING. Last step as a share of the body's way, stick animal: none 1.36, late 1.2, ease 0.8, square 0.5.
  The price: the foot comes down more steeply (the root of the toes is 150 mm above the ground one picture before it stands, not 107), and the jump in the knee stays as it is (9 degrees with the stick, 11 with the rough animal). Not decided.
- The next idea was more weight on the third difference in `walk._softest` (variable JERK in the patch); it had only just been started. If neither helps, look at how the pictures of the legs' poses follow each other round the landing, or let two pictures more pass between the air and the ground.
- Look at the finished animals first: any change of `walk.py` must leave the walks of Triceratops and Stegosaurus as they are, so make it a number with today's behavior as its default.

**Open: speed.** `scales.large` compares every large scale with every other one: about 22 minutes for the 27,000 of this animal. `trial/large_quick.py` gives the same to the last digit in 7 seconds. Take it into `scales.py` once and compare the skins of Triceratops and Stegosaurus.

**No result yet** on claws, eyes, folds, plants, joints and the new passage of the README: their code was read and a few pictures were opened, but nothing was reported.
