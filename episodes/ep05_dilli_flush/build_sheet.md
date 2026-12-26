<!-- CLAUDE WRITES THIS FILE from script.md. -->

# Build sheet: Poori Dilli ek saath flush kare

**Status:** models built, all nine shots animated, captions timed to estimated voices. Left: voices (voice_list.md), real sound picks, 1080p export.

| Needed | Decision | Library name |
|---|---|---|
| Gupta uncle | built new | gupta_uncle |
| Toilet | built new | toilet |
| Uncle's bathroom, the lane | built new | bathroom, gali |
| Guttu, rooftop, studio, skyline | reuse | guttu, terrace, studio, skyline |
| Hands and buttons, buckets, pools, pipes, water, wave, newspaper | simple shapes in scenes.py | |

- The wall of hands has no real count on it. The tower has 48 pools, the true number behind "pachaas".
- The happy and angry water drops in S6 are an animation choice for the "Rajiv Chowk" line.
- Sounds are stand-ins made by studio/make_stand_ins.py and library/sounds.
- After recording: `python studio/lines.py episodes/ep05_dilli_flush` times the captions, then `sound`.
