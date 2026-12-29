<!-- CLAUDE WRITES THIS FILE from script.md. -->

# Build sheet: KAUWA-LI

**Status:** animated, voices recorded, waiting for the maker's OK. New models: crow, samosa. Sounds are stand-ins (studio/make_stand_ins_2.py) until the maker picks real ones. Source frames in the table are from the plan; episode.json has the final timing.

9:16, about 39 seconds, 30 fps. Frames below are source frames inside each shot.

## Characters, props and sets

| Needed | Decision | Library name |
|---|---|---|
| Crow | build new: bent head feather, wings, beak, lids; black or grey neck | crow |
| Samosa | build new, shared with ep09 | samosa |
| Scientist | restyle: doctor in a white coat, with a silly mask | doctor |
| Guttu, driver_v2, auto, terrace, studio, delhi_street, phone, counter | reuse | |
| Mask, net, box, calendar, harmonium, tabla, dark glasses, spotlights, frame, garland, wire | simple shapes in scenes.py | |

## Shots

| Shot | Set | Camera | Movement and key frames | Clip |
|---|---|---|---|---|
| S1 (120) | street, inside a crow's eye | Extreme close, slow push | Driver bites a samosa in the reflection 10 and 40. Lid narrows 60 to 75. Pupil snaps small 78 | 01 |
| S2 (180) | terrace | Medium, slow drift | Tiffin opens 20, shuts 50, opens 80, shuts 110, opens 140. Same delight each time | 02 |
| S3 (135) | studio | Straight on | ASLI FACT stamp 6. Scientist pops up 24. Net drops 100. Counter 0 to 7, 60 to 112. Freeze 114 | 03 |
| S4 (110) | studio | Slow slide, then shake | Mask tiptoes past 1 to 40. Freeze 40 to 50. Crows fill the frame 52. Counter spins to 47, 60 to 90 | 04, first half |
| S4B (75) | studio | Push to the phone | "7" beside "47", held to 30. KAUWA PARIVAAR phone 32, replies pop 36 to 70 | 04, second half |
| S5 (75) | delhi_street | Medium | Crow's beak in the samosa, driver swings his towel 14 to 26, crow leaves 22 to 50, eye flash freeze 60 | 05 |
| S6 (105) | delhi_street | Slow pull back | Card to 18. Driver steps out 18, stretches 24 to 44. Shadow 48. Crows everywhere, all heads turn 80 | 06 |
| S7 (75) | delhi_street, dark | Push in, shake | Spotlights 2, 6, 10. Rows of crows with harmonium. Leader throws a wing out 14 | 07 |
| S8 (75) | same | Three pushes on 1, 26, 51 | Clap and lean in on each beat. Driver sweats | crow sounds |
| S9 (105) | same | Medium two-shot | Driver grabs Guttu 6. Guttu's head turns 50 to 64. Still for 20 frames | 08, 09 |
| S10 (105) | same | Slow push, then very fast | Leader walks 1 to 24. Wing under 28 to 44, photo out 52. Wipes a tear 70. Looks up 86. Push into the eye 92 to 105 | none |

## Notes

- The driver never touches the crow.
- S3 and S4 crows are fully black. From S5 they have a grey neck.
- Qawwali rows have no caps, words or places that point to any religion.
- Guttu's specs are down in every shot.

## Maker's changes after the first preview

- S1: no giant eye. The driver and the leader crow fight over one samosa, then the crow remembers his face while the years pass.
- S2: the tiffin sits beside Guttu and opens away from him. Nothing covers his face.
- S3: no box and no white frame. The scientist puts the mask on when the narrator says "mask", then a cage shows all seven crows.
- S5: the white photo frame is now a WANTED poster (ui/wanted.png).
- S6 and S7: no caption where the screen already says it (3 SAAL BAAD, KAUWA-LI).
- S9: the driver begs with his hands together, clear of Guttu.
- S10: the mala is on the driver's photo (ui/driver_photo.png), not on the samosa. The video no longer loops to its first frame.
