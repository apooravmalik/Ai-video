<!-- CLAUDE WRITES THIS FILE from script.md. -->

# Build sheet: Ek kagaz ko 42 baar fold karo

**Status:** models built, all shots animated, captions timed to estimated voices. Left: voices (voice_list.md), real sound picks, 1080p export.

| Needed | Decision | Library name |
|---|---|---|
| Paper stack, Moon, stars, Moon's surface, sarkari counter | built new | paper_stack, moon, stars, moon_ground, sarkari_counter |
| Guttu, driver, rooftop, studio, skyline, Earth (brake removed) | reuse | guttu, driver_v2, terrace, studio, skyline, earth_brake |
| Permit form, folds, layers, fist, Everest | simple shapes in scenes.py | |

- True scale: S5 has Everest 8.85 and the stack 13.4 units high. S6 and S7 have the Moon at 12, 41 folds at 6.87 and 42 folds at 13.74. Widths and the sizes of Earth and Moon are not to scale.
- S8 is split into S8 and S8B; the climb into S9, S9B, S9C; the counter into S10, S10B, S10C.
- Sounds are stand-ins made by studio/make_stand_ins.py and library/sounds.
- After recording: `python studio/lines.py episodes/ep06_kagaz_42` times the captions, then `sound`.
