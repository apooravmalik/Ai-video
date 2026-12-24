# Build sheet: Agar Duniya Ruk Jaaye

Approved by the maker through the plan review. Follow script.md and library/guttu.md.

## World rules (every shot)

- 1 unit = 1 m. x is EAST and is screen right in every shot, including space. Camera looks along +y.
- z = 0 is the street. Roof floor of Guttu's building is z = 6. Garbage heap top is z = 1.
- Guttu at scale 0.4 (about 1.2 m). Full driver about 1.7 m. Auto at its library size.
- Everything loose moves +x. Nothing explodes, no blood, nobody hurt.
- The heap is about 400 m east in the story. Sell the distance by scrolling ground, not by a huge set.
- Guttu in the air: same lying pose, gamcha and tiffin still, `waving` near 0. He touches nothing.
- No on-screen sound words.

## Characters, props and sets

| Needed | Decision | Library name | Notes |
|---|---|---|---|
| Guttu + tiffin | reuse | guttu | lying and flying are poses |
| Parked auto, flipped auto | reuse | auto | hide DRIVER_root while the driver is elsewhere |
| Driver, whole body | build new | driver_full | same face and shirt as drv(), legs |
| Two-storey roof house, street, garbage heap | build new | delhi_street | |
| Buildings that shear | build new | break_a, break_b, break_c | base and upper part separate |
| Earth, India marker, giant brake | build new | earth_brake | |
| Speedometer | build new | speedometer | reads 1,400+ km/h |
| Coast and sea | build new | sea_coast | sea surges +x |
| Banner KABOOT-ER EXPRESS | build new | express_banner | unrolls |
| Clouds, skyline, studio | reuse | cloud, skyline, studio | |
| Chai cup, rubble, debris, dust, "1 SECOND LATER" card | simple shape | | dust(), box(), label() |

## Shots (frames are estimates at 30 fps; the voice clips decide)

| Shot | Set | Camera | Movement and key frames | Clips | Sounds from the script |
|---|---|---|---|---|---|
| S1 hook | delhi_street | medium wide: roof and parked auto below | Guttu half-lying at roof edge, tiffin beside; driver stands with chai; slow drift in. 135f | 01 | traffic, cut dead at end of line |
| S2 claim | roof | close on Guttu | goggles adjust f10-25; driver sips f60. 105f | 02 | sip |
| S3 fact | space: earth_brake (brake away) | zoom out | Earth turns west to east (surface moves +x), tiny Guttu on Delhi, speedometer above. 270f | 03 | whoosh, beep |
| S4 brake | space | push to Earth | brake clamps f8-20, spin stops. 45f | | screech |
| S5 shear | delhi_street + break_a/b/c | wide side view, slow motion | bases stop f0, upper floors shear and fall +x, vehicles slide +x. 150f | 04 | boom, crash, rumble |
| S6 flight | street with open corridor | wide side view | Guttu lying and driver fly +x through a clear straight gap, visibly empty. 90f | 05 | whoosh_big |
| S7 coast | sea_coast | high three-quarter | sea surges +x over the land. 60f | (04 tail) | crash |
| S8 calm | sky, ground scrolling below | close on Guttu | Guttu and gamcha frozen; only ground debris is hit by wind. 210f | 06, 07 | silence: no sfx, no music |
| S9 restart | delhi_street far end | wide | card "1 SECOND LATER" f0-24; rubble jerks f30; auto flips f36-54; Guttu lands softly on heap f75; driver drifts down onto the auto. 180f | 08 | engine, crash (big), puff |
| S10 plan | rubble city, heap | medium | dust clears; Guttu sits like on a sofa, clean; driver hangs upside down from auto, chai cup on head. 90f | 09 | |
| S11 express | same | slightly wider | banner unrolls f0-20; a building falls in the background. 165f | 10, 11 | snap, crash (low), rumble |
| S12 agla | same | slow push to Guttu | hold 1.5 s after the driver's line, then Guttu turns his head slowly to camera. 105f | 12 | gutar_gu |

Music: music_loop, low, dips under voices; silent after the traffic cut in S1 and through S8 and the S12 pause.

## Voice list (clip, who, Devanagari text)

01 narr, 02 guttu, 03 narr, 04 narr, 05 driver, 06 guttu, 07 narr, 08 narr, 09 guttu, 10 guttu, 11 driver, 12 guttu. Text and styles are in voice_list.md.
