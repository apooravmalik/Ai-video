<!-- CLAUDE WRITES THIS FILE from script.md. The maker checks it before anything is built. -->

# Build sheet: Zeher vs Aankhein

**Status:** build sheet approved 2026-12-30. Cobra built, all 8 shots animated. Voices, sounds and music are in. Next: the maker's OK on the preview, then export. Final timing is in episode.json.

9:16, 30 fps, about 20 to 22 seconds. Frames are source frames inside each shot.

## Characters, props and sets

| Needed in the script | Decision | Library name | Why, or what to build |
|---|---|---|---|
| Guttu, specs down | reuse | guttu | `goggles_on()` in every shot. Smug all the way through |
| Cobra (nagin) | **build new** | cobra | She acts and fills the frame. Olive-gold, cream belly, big unblinking eyes with NO lids, small fangs, forked tongue. Cream specs mark on the hood. Moving parts: neck bends, head, jaw, tongue, hood (closed to open) |
| Rooftop | reuse | terrace | |
| Wall Guttu leans on | simple shape | | Chest-high parapet in scenes.py, matching the terrace. She rises behind it |
| Drop of venom | simple shape | | Glossy amber drop on a fang tip |
| Feather | simple shape | | One blue-grey feather on black |

One new model. Everything else is reused or a simple shape.

## Shots

| Shot | Set | Camera | Movement and key frames | Line |
|---|---|---|---|---|
| S1 (75) | terrace | Extreme close on a fang, then a quick pull back | Drop swells 1 to 30, falls 34 to 44. Pull back 44 to 75: she is right behind Guttu, who hasn't noticed | 01 Narrator, first part |
| S2 (60) | terrace | Medium, slow drift in | Guttu leans on the wall. She rises over him 1 to 40, sways, stops | 01 Narrator, rest |
| S3 (75) | terrace | Two-shot | Guttu's head turns to her 6 to 20, body 4 frames later. Leans closer on "aankhon" | 02 Guttu |
| S4 (45) | terrace | Tight on her face | Total stillness. One tongue flick at 26. Her eyes never close | silence, about 1.5 s |
| S5 (90) | terrace | Back to the two-shot | Guttu turns to us, one wing pointing back at her with pride | 03 Guttu |
| S6 (110) | studio | Straight on, slow push to her eye | Her eye fills the frame. A clear scale glints across it 40 to 60 | 04 Narrator |
| S7 (75) | terrace | Fast push to Guttu, then hold | Guttu smug. Behind him the hood opens 44 to 54: her specs mark matches his specs. Lunge 66 to 70 | 05 Guttu |
| S8 (75) | black | Locked | Black. One feather rocks down 8 to 70 | 06 Guttu, voice only |

- The bite is never shown: it cuts to black on the snap. No blood, no injury.
- Faces and hood stay inside the Reels and Shorts safe box.
- Narrator at 1.13 speed, Guttu at normal speed.

## Maker's answers (2026-12-30)

- Build it.
- "Main ek expert hoon" stays after the narrator's correction, as in the script.
- No last line for the cobra. It ends on "Sharma gayi."
- Sounds ticked: hiss as she rises; romantic tune then record scratch; whoosh when the hood opens; and also "Only SNAP, no music".

## Changed while animating

- S7: the real specs mark is on the BACK of an Indian cobra's hood. So she turns her back, the hood opens and shows it beside Guttu's specs, then she whips round. Snap frame: 117.
- S1: he can already be seen beside her when the camera pulls back.

## Maker's changes after the first preview (2026-12-30)

- Hearts on Guttu, and he pulls his specs down to look at her. This is an exception to "specs always down over his eyes", asked for by the maker, for this episode only.
- S3: specs slide down his beak 34 to 41 (on "aankhon"), heart eyes, hearts float up from 43. S5: the same all through. S7: he pushes the specs back up 7 to 12, before the expert line, so they still match her hood. The hearts float until the SNAP.
- Voices through Claude in Chrome, sound effects from Openverse.

## Voices and sounds (2026-12-30, all picked or approved by the maker)

- Music: "more filmy" romantic theme, made by make_music.py, from S3 until the record scratch.
- Hiss: Angry snake hissing. Scratch: Record Scratch #2. Hood: T-shirt swipes. Horror sound as she turns on him: Dramatic2. SNAP: Crunchy Bite. Then silence.
- Guttu's voice: smoother, slower, lazily in love (see voice_list.md). Long silences inside clips are trimmed by studio/lines.py; originals are in voice/raw/.
- n01 runs over S1 and S2 on purpose, so ignore the "FIX: line n01" message.

## Still open

- The maker's OK on the preview with sound, then `film` and `finish`.
