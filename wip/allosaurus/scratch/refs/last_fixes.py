"""last_fixes.py ROOT: the corrections after the last read of the references pull request. Every old text must be there once."""
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])


def change(name, *pairs):
    p = root / name
    t = p.read_text()
    for old, new in pairs:
        assert t.count(old) == 1, (name, t.count(old), old[:90])
        t = t.replace(old, new)
    p.write_text(t)


change(
    "README.md",
    (
        "  Each guide says exactly how it uses the two words.\n"
        "- **Assumptions, and why** is what no fossil decides: what was chosen, the reason, and what would also fit.\n"
        "- **References** is every work that was used, with a link, and a note if it could not be read in full.\n",
        "  A guide that uses the two words says exactly how.\n"
        "- **Assumptions, and why** is what no fossil decides: what was chosen, the reason, and what would also fit. Where no\n"
        "  reason is on record, the guide says so.\n"
        "- **References** is every work that was used, with a link where there is one, and a note if it could not be read in\n"
        "  full.\n",
    ),
    ("how far its forelegs bend, the length of the horn on its brow, and how low", "how far its forelegs bend, the length of its brow horns, and how low"),
    (
        "Its size, because one paper gives two lengths for its thigh bone, its colors, its large wings, and its lips",
        "Its size (one paper gives two lengths for its thigh bone), its colors, its large wings, and the length of its body feathers",
    ),
    ("Nearly everything but one wing: head, neck and legs,", "Nearly everything but part of one wing: head, neck, trunk and legs,"),
)
change(
    "CHANGELOG.md",
    (
        "It gives the reason for each assumption and what would also fit, and it lists every work that was used, with a link. The",
        "For each assumption it gives the reason, or says that none is on record, and what would also fit. It lists every work that was used, with a link where there is one. The",
    ),
)
change(
    "quetzalcoatlus_northropi/sculpt/README.md",
    (
        "| Span | 10.00 m | Lower end of the 10–11 m estimate discussed by Witton and Habib 2010. They note that the data behind it had not been published |",
        "| Span | 10.00 m | Lower end of the 10–11 m in Witton and Habib 2010. The data behind that estimate had not been published, they write, but one of them and other researchers had confirmed it, and it agrees with published wing proportions of the family |",
    ),
    (
        "| Fourth finger | Starts 2.744 m from the midline | Their estimate of 47% of wing length, applied to each 4.80 m projected shoulder-to-tip distance |",
        "| Fourth finger | Starts 2.744 m from the midline | It takes up 47% of the wing length, a number that they quote from Unwin et al. 2000. Table 3 of that study lists the wing bones of a smaller *Quetzalcoatlus*, TMM 42422: the finger makes up 1,102 of their 2,330 mm. Applied here to each 4.80 m projected shoulder-to-tip distance |",
    ),
    (
        "Only part of one wing of this species is known, so most of the animal is a reconstruction. What matters most for the\nlook comes first.\n",
        "The type specimen keeps only part of one wing. Andres and Langston 2021 refer six more giant specimens to the species,\n"
        "but nothing in this build is recorded as taken from them. So most of the animal is a reconstruction. What changes its\n"
        "size or look most comes first.\n",
    ),
    (
        "| **Head and neck:** a long, toothless bill",
        "| **Size:** 10.00 m from wing tip to wing tip | A trial value at the low end of the 10 to 11 m in Witton and Habib 2010 | Up to 11 m |\n"
        "| **Head and neck:** a long, toothless bill",
    ),
    (
        "with a forward bend at the knuckles and swept tips, and the place where the membrane meets the leg | The fossil leaves the trailing edge and the attachment to the leg open. The outline is artistic | The glider in the flight experiment uses two idealized panels of 7.2 m² in all |",
        "with a forward bend at the knuckles and swept tips. The rear edge meets the leg a third of the way from knee to ankle, and no membrane joins the two legs | The fossil leaves the trailing edge and the attachment to the leg open. The outline is artistic. The flight experiment does not use it, but two idealized panels of 7.2 m² in all | A membrane that reaches the ankle, as Witton and Habib 2010 assume in one place. They list two earlier reconstructions with 9.55 and 11.36 m² |\n"
        "| **Trunk:** about 1 m long from the hips to the start of the neck, 0.56 m wide and 0.57 m deep at the shoulders | No bone of it is used, and no reason for its size is recorded. The trunk of the flight rig is about as long and as wide | About 0.65 m for chest and belly together, as Witton and Habib 2010 expect for this species |\n"
        "| **Coat:** fine strokes like filaments on head, neck and trunk | No reason is recorded | Not worked out |",
    ),
    (
        "the length of the limbs and the spread of the toes | No part of them is known from this species | Not worked out |",
        "the length of the limbs and the spread of the toes | The wing of the type specimen says nothing about them. They are an artist's choices | Not worked out |",
    ),
    (
        "| **Shoulders and wrists:** 0.40 m between the shoulders, and the place and bend of the wrist | The width comes from the training rig. The wrist is a choice | Not worked out |",
        "| **Shoulders, wrists and small fingers:** 0.40 m between the shoulders, the place and bend of the wrist, three small clawed fingers on each hand | The width comes from the flight rig. The wrist is a choice. For the small fingers no source is noted | Not worked out |\n"
        "| **Pose and joints:** a glide with both wings stretched out and the legs trailing. Only the shoulders turn: the wings rise and sink by up to 20 degrees, their front edges by up to 17 | The flight rig has three stiff bodies, the trunk and the two wings. For the pose and the limits no reason is recorded | Not worked out |",
    ),
    (
        "[10.1080/02724634.2021.1907587](https://doi.org/10.1080/02724634.2021.1907587) |",
        "[10.1080/02724634.2021.1907587](https://doi.org/10.1080/02724634.2021.1907587). Only the abstract was read for this list |",
    ),
    (
        "| Witton and Habib 2010 | Witton MP,",
        "| Unwin et al. 2000 | Unwin DM, Lü J, Bakhurina NN. 2000. On the systematic and stratigraphic significance of pterosaurs from the Lower Cretaceous Yixian Formation (Jehol Group) of Liaoning, China. Mitteilungen aus dem Museum für Naturkunde in Berlin, Geowissenschaftliche Reihe 3:181-206. [10.5194/fr-3-181-2000](https://doi.org/10.5194/fr-3-181-2000). Only its Table 3 was used |\n"
        "| Witton and Habib 2010 | Witton MP,",
    ),
    (
        "  projected membrane. Integrating the difference of those curves from 0.20 to 5.00 m and doubling gives the area\n  in the table. The membrane extends farther inward under the body to close the join.\n",
        "  projected membrane. Integrating the difference of those curves from 0.20 to 5.00 m and doubling gives the area\n"
        "  named in the [assumptions](#assumptions-and-why). The membrane extends farther inward under the body to close the\n  join.\n",
    ),
)
change(
    "stegosaurus_stenops/sculpt/README.md",
    (
        "To the side the tail stops earlier: its root has tight joints (Gilmore 1914), and the long feet of the plates tie its bones together (Carpenter 1998).",
        "To the side the tail stops earlier: closely fitting joints run nearly to its tip (Gilmore 1914), and the long feet of the plates tie its bones together (Carpenter 1998).",
    ),
    (". Called Higgs 2024 in `adult.json` |", " |"),
)
change(
    "stegosaurus_stenops/sculpt/adult.json",
    (
        "because its root has tight joints (gilmore1914) and the long feet of the plates tie its bones together (carpenter1998)",
        "because closely fitting joints run nearly to its tip (gilmore1914) and the long feet of the plates tie its bones together (carpenter1998)",
    ),
)
json.loads((root / "stegosaurus_stenops/sculpt/adult.json").read_text())
T = (root / "triceratops_horridus/sculpt/README.md").read_text()
after = next(line for line in T.splitlines() if line.startswith("| **Brow horns:** 0.9 m long above the eye socket"))
change(
    "triceratops_horridus/sculpt/README.md",
    (
        after + "\n",
        after + "\n"
        "| **Species:** the skeleton counts as *T. horridus*, so the nose horn is short | The museum lists it under this name. But it was put together from about ten animals, and Hatcher et al. 1907 call the mount *T. prorsus*. The nose horn of the scan, which would help to tell the two apart, is plaster | *T. prorsus*, with a long nose horn |\n",
    ),
)
change(
    "tyrannosaurus_rex/sculpt/README.md",
    (
        "The plain gray-brown and the paler belly follow large living animals. The bars, the mask, the horn and the eyes are invented | Any other color |",
        "The plain gray-brown follows large living animals. The paler belly is a choice. The bars, the mask, the horn and the eyes are invented | Any other color, also one without a paler belly |",
    ),
    (
        "who pair it with 3.9 m strides. Narrow track: McCrea et al. 2014, whose animals walked faster |",
        "who pair it with 3.9 m strides. The 3.6 m were chosen at the short end of what tracks show: a smaller animal in McCrea et al. 2014, which walked faster, made strides of about 3.5 m. The narrow track follows the same tracks |",
    ),
    (
        "Published estimates are 0.57 to 0.80 m for Sue and from 0.38 m for other adults, so this one is at the rear edge |",
        "Hutchinson et al. 2011 give 0.57 to 0.80 m for Sue and 0.38 to 0.57 m for three other adults, so this one is at the rear edge |",
    ),
    (
        "Paleobotany of an extraordinary pond deposit from the middle Hell Creek Formation, Harding County, South Dakota. Geological Society of America Abstracts with Programs 38(7):380 |",
        "Paleobotany of an extraordinary pond deposit from the middle Hell Creek Formation (upper Maastrichtian; Upper Cretaceous) of Harding County, northwestern South Dakota. Geological Society of America Abstracts with Programs 38(7):380. [Abstract](https://gsa.confex.com/gsa/2006AM/webprogram/Paper116412.html). Printed as an abstract only |",
    ),
)
change(
    "velociraptor_mongoliensis/sculpt/README.md",
    (
        "Turner et al. 2007 infer 14 on the forearm from the bumps on a relative's bone, but 14 would cover only about half of it.",
        "Turner et al. 2007 infer 14 on the forearm from the bumps on a bone that they published as Velociraptor but that [may belong to a relative](#where-the-sources-disagree). Yet 14 would cover only about half of it.",
    ),
    (
        "| Feathers of 165 mm on the forearm and 180 to 220 mm on the hand, last tail feathers of 90 to 310 mm |",
        "| Smaller wings, with feathers of 165 mm on the forearm and of 180 to 220 mm on the hand, or larger ones with a longest feather of 340 mm. Last tail feathers of 90 to 310 mm |",
    ),
)
change(
    "nanaimoteuthis_haggarti/sculpt/README.md",
    (
        "[Pages](http://tolweb.org/Cirrata)",
        "[Pages](http://tolweb.org/Cirrata), [copy of May 2025](https://web.archive.org/web/20250507164541/http://tolweb.org/Cirrata/)",
    ),
)
print("done", root)
