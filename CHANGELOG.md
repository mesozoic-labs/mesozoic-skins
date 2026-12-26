# Changelog

What has changed in the animals and their tools. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the numbers follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html). The [front page](README.md#versions) says how to make a release.

## [Unreleased]

## [0.1.0] - 2026-12-26

The first release: four life-size animals, built in Blender from published measurements. Each comes with its painted `.blend`, a MuJoCo model that moves, its skin for MuJoCo, and the scripts and the evidence behind it.

### Added

- *Tyrannosaurus rex*, the size of the skeleton called Sue: 12.3 m long, about 9.2 tonnes, with its walk.
- *Triceratops horridus*, the size of the skeleton called Hatcher: 6.8 m long, about 5.8 tonnes, with its walk.
- *Velociraptor mongoliensis*: 1.7 m long with its tail feathers, about 14.6 kg, with its walk.
- *Nanaimoteuthis haggarti*, a finned octopus: 8 m long with its arms stretched out, about 3.6 tonnes, with its swim.
- `tools/sculptkit/`, the sculpting tools that all animals but the T. rex share.
- Tools that export a skin to MuJoCo, make a small file for the website, give the T. rex's training model its skin and start a new skin from any training model.
- Version numbers for the animals and releases, and this changelog.
