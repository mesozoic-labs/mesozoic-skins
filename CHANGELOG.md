# Changelog

What has changed in the animals and their tools. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the numbers follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html). The [front page](README.md#versions) says how to make a release.

## [Unreleased]

### Added

- Scripts for a life-size *Quetzalcoatlus northropi* with a 10 m span, painted wings, a recorded glide from the flight example and checks on the exported skins.

### Changed

- Every guide now keeps apart what is known and what had to be assumed. For each assumption it gives the reason, or says that none is on record, and what would also fit. It lists every work that was used, with a link where there is one. The [front page](README.md#references-and-assumptions) leads to all of them.
- `tools/sculptkit/`: in a walk, feet can now land softly, and laying scales on a large hide takes about half the memory. The finished animals come out the same.

### Fixed

- Entries in the guides that lacked pages, volumes or authors are complete now.
- *Quetzalcoatlus northropi*: the guide and `make.py` find the flight model again, which has moved inside `mesozoic-labs`.

## [0.2.0] - 2026-12-27

### Added

- *Stegosaurus stenops*, the size of the skeleton called Sophie: 5.7 m long, about 1.7 tonnes, with its walk and five poses.
- *Keuppia levante*, a small octopus: 32 cm long with its arms stretched out, about 170 g, with its swim and five poses. It can be shown with or without fins.

### Changed

- `tools/sculptkit/` has more tools for scales, plates, hooves, suckers and the sea. The Triceratops and the Nanaimoteuthis are built with them now, and their finished files stay the same.

### Fixed

- `tools/release.py`: a release that is prepared again on a later day now gets the date of that day.

## [0.1.0] - 2026-12-26

The first release: four life-size animals, built in Blender from published measurements. Each comes with its painted `.blend`, a MuJoCo model that moves, its skin for MuJoCo, and the scripts and the evidence behind it.

### Added

- *Tyrannosaurus rex*, the size of the skeleton called Sue: 12.3 m long, about 9.2 tonnes, with its walk.
- *Triceratops horridus*, the size of the skeleton called Hatcher: 6.8 m long, about 5.8 tonnes, with its walk.
- *Velociraptor mongoliensis*: 1.7 m long with its tail feathers, about 14.6 kg, with its walk.
- *Nanaimoteuthis haggarti*, a finned octopus: 8 m long with its arms stretched out, about 3.6 tonnes, with its swim.
- `tools/sculptkit/`, the sculpting tools that all animals but the T. rex share.
- Tools that export a skin to MuJoCo, make a small file for the website, give the T. rex's training model its skin, and start a new skin from a training model.
- Version numbers for the animals and releases, and this changelog.
