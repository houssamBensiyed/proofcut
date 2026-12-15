# Cassini visual references

Run `python -m studio reel examples/cassini --proof` from the repository root to inspect both animated sequences. For one silent clip use `--shot Saturn` or `--shot Rings` without the proof flag. With no flags the command joins the two half-minute shots. The original hosted sound mixes are separate from these visual sources.

- [Spacecraft assembly](../../tools/designs/cassini.mjs) with foil, dish panels, instruments, radio antennae and a truss boom
- [Camera sequence](shots/Saturn.camera.json), [lighting and atmospheric timing](../../studio/cinema/saturn.py) and [planet and ring shader](../../studio/cinema/shaders/planet.fs)
- [Print plates](../../studio/cinema/textures.py) and [animation](../../studio/cinema/cassini.py) for the gap, orbital passes and comparison with Mimas

These studies are interpretive reconstructions. Orbital paths, spacecraft scale, relative positions and time are schematic. See [the production guide](../../docs/cinema.md) to design a different subject.
