# Build sheet: Ostrich ki aankh, dimaag se badi!

Approved by the maker. Follow script.md and library/guttu.md.

## Text safe zone (every shot)

- All text stays inside x 65 to 888, y 288 to 1248 on the 1080 x 1920 frame. That box is clear of the buttons and text on both Instagram Reels and YouTube Shorts.
- Captions and sound words: `"safe_zone": true` in episode.json moves and shrinks them automatically. The contact sheet shows the box in green; the video doesn't.
- Text inside the 3D picture ("5 cm" on the ruler, "70 KM/H" on the speed camera) is not moved automatically. Frame it inside the box and check it on the contact sheet.
- Caption heights: about 0.60 normally, 0.20 when a face or the action sits low.

## Characters, props and sets

| Needed in the script | Decision | Library name | Why, or what to build |
|---|---|---|---|
| Guttu | reuse | guttu | Smug and still. Keeps goggles, gamcha, chappals, tiffin |
| Safari hat, binoculars | build new | safari_kit | Hat has a floppy brim pivot. Binoculars held wide end to the eyes |
| Ostrich | build new | ostrich | Big eyes with lids, long bendy neck, running legs, fluffy body. No lines |
| Lion | build new | lion | Hides, gulps, growls, throws the shadow. Cartoon, not scary |
| Eyeball: ostrich, horse, human, lion | build new, once | eyeball | One model: change iris colour, pupil shape and size. Lids for the giant close-ups |
| See-through skull | build new | ostrich_skull | Glassy skull with two eye sockets and a small gap for the brain |
| Brain | build new | brain | Walnut-sized, small worried face for the squeeze |
| Grassland | build new | savanna | Dry grass, flat-top trees, bushes, sand patch |
| Speed camera | build new | speed_camera | Pole, flash, live number |
| Fact studio | reuse | studio | |
| Ruler, sand mound, walnut, dust, sand from ears | simple shape | | |

## Shots (30 fps; the voice clips decide the final lengths)

| Shot | Set | Camera | Movement and key frames | Clips | Sounds from the script |
|---|---|---|---|---|---|
| S1 hook | savanna | eye fills frame, fast pull back | hold f0-12, blink f12-18, pull back f24-36, ostrich tilts head f45. 75f | 01 | wet blink f12, whoosh f24 |
| S2 expert | savanna | medium, slow drift in | looks through backwards binoculars f0, lowers them f25-37, goggles snap down on "expert" f44 (maker's note: always), whole hat slips forward f80. 100f | 02 | hat flop f80 |
| S3 eye | studio | straight on, slow slide | eyeball pops f2-14, ruler snaps beside it f30, "5 cm" lights up f36, horse eye rolls in f70-84, human eye f82-96. 125f | 03 | pop f2, ruler snap f30, plops f84, f96 |
| S4 brain | studio, second colour | skull large and centred | eye one squeezes in f15-27, eye two f33-45, brain runs up f60, shoves f72-110, pops in squashed f115. 140f | 04 | squish f27, f45, eep f115 |
| S5 superpower | savanna | ostrich's view, three zoom steps | zooms f15, f35, f55, lion behind a tiny bush f58, gulp f85. 105f | 05 | fast zoom x3, gulp f85 |
| S6 escape | savanna, speed camera in front | wide side view | ostrich winds up f0-10, gone f14, dust f12-50, flash and "70 KM/H" f55. 90f | 06 | engine rev f0, camera click f55 |
| S7 myth | savanna, sand patch | medium wide, almost still | dust clears f0-25 onto Guttu, head in sand, bum up; one chappal wiggles f120. 155f | 07, 08 | record scratch f3 |
| S8 punchline | same | push to Guttu, then lion's eye | shadow slides over f0-30, head comes out f45-65, sand pours f65-130, his line, cut to lion's eye f150-165. 165f | 09, 10 | sand trickle f65, growl f20 |

Estimate: about 31 seconds, before voices. S7 and S8 have the most speech for their length, so they may stretch.

Ending (maker's note: the eye alone didn't read as a lion): the lion's angry face and growl first, then a fast push into his eye.

Loop: the lion's eye in the last frame has the same position, size and pupil as the ostrich's eye in frame 1.

## Voice list

01 narr, 02 guttu, 03 narr, 04 narr, 05 narr, 06 narr, 07 narr, 08 guttu (muffled), 09 narr, 10 guttu. Narrator Charon at speed 1.13, Guttu Algenib at normal speed.

## Sounds

- In the library: whoosh, whoosh_short, pop, snap, plop, engine, scratch.
- To generate: wet_blink, hat_flop, squish, eep, gulp, camera_click, sand_trickle, growl.

## Facts

- Eye about 5 cm across, largest of any land animal, larger than the brain: IFAW, IFLScience.
- Walnut-sized brain: DNA India.
- 70 km/h: Live Science, quoting Smithsonian's National Zoo. https://www.livescience.com/animals/birds/do-ostriches-really-bury-their-heads-in-the-sand
- Sand myth: Smithsonian's National Zoo. https://nationalzoo.si.edu/animals/news/how-fast-ostrich-and-more-fun-facts
- "Badi aankhon ke baad jagah hi kam bachi" (clip 04): gives a cause. No source found: kept as the maker's joke.

## Maker's answers

1. Clip 04 stays exactly as written: it is a joke around the fact.
2. Safari hat goes on top of the kadhai.
3. Music: the usual library loop.
