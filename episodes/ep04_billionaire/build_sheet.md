<!-- CLAUDE WRITES THIS FILE from script.md. The maker checks it before anything is built. -->

# Build sheet: BILLI-ONAIRE

**Status:** models built (`billi`, `rasgulla_bowl`, `cash_pile`), all shots animated. episode.json has the final frames. Shot 3 is split into S3 (gene) and S3B (lick), so there are six voice clips: see voice_list.md. Lick, gulp, cash register, bass hit, thud and shutter are stand-ins made by make_music.py until the maker picks real ones. Voices recorded and fitted, 1080p exported. Left: the maker's listen, and real sound picks if wanted.

Pose change (the maker's words): "Gutuu is lying down in thr first and last scene, change its poses". S2: he stands and raises a finger on "Main...". S7: he sits back on a cash stack and sips the chai. He still lies down in S4 and S5.

Tools gained: `"tracks"` in music (several pieces), `"flash"` in acting (camera flashes), `"pop": false` on sound words (growing text), `"hard_stop"`.

9:16, about 18.5 seconds. Two pieces of music. One sound word (CHING).

Ending reference from the maker: a short 3D meme reel. What to match is its energy, not its characters or design: a tiny dip in sound, quick pops about 0.15 s apart, a shout about 1.5 s long and roughly twice as loud as the talking, a hard cut to wide, a burst of 7 hits about 0.11 s apart, then a dead stop.

## Characters, props and sets

| Needed in the script | Decision | Library name | Why, or what to build |
|---|---|---|---|
| Billi (S1, S3 to S7) | build new | billi | Original toy cat, big head, blank half-lidded stare. Needs: head, jaw, tongue, eyelids, tail, paws; three throat lumps that slide down; a body that can balloon to 1.8x; hidden gold chain, shades, top hat and gold teeth, each on its own pivot |
| Bowl with giant rasgulla (S1 to S3) | build new | rasgulla_bowl | Steel katori, syrup, one giant rasgulla on its own pivot. Will come back |
| Cash pile (S4) | build new | cash_pile | Bundles that can be removed one by one. Invented note design: a paw print and the ₹ sign, no portrait, no real banknote |
| Guttu (S2, S4 to S7) | reuse | guttu | Specs down in every shot (`goggles_on`). Never reacts |
| Driver with chai (S4, S5, S7) | reuse | driver_v2 | `tired`, then `shock`, then `panic` in the air, elbows and knees bent |
| Rooftop (S1, S2, S4 to S7) | reuse | terrace | |
| Grid backdrop (S3) | reuse | studio | |
| Chai cup, DNA ladder, flying notes, coin rain | simple shape | | Notes are low-detail copies with different timing |
| "₹100 CRORE = 1 BILLION" counter | simple shape | | `label`. The library counter has only five digits |

## Shots

Frames are at 30 a second inside each shot. The voice clips will stretch or shorten them.

| Shot | Set | Camera | Movement and key frames | Clip | Sounds from the script |
|---|---|---|---|---|---|
| S1 Hook (0-3s) | terrace | Close, rasgulla fills the lower half, slow push | Billi's nose creeps in f1-45, stops 0.1 from the rasgulla, one blink f60 | 01 | none |
| S2 Expert (3-5.5s) | terrace | Medium on Guttu, slow drift | Guttu lounging beside the bowl. Only the beak moves | 02 | none |
| S3 Gene (5.5-12s) | studio | Straight on, then a cut to billi and rasgulla | DNA ladder spins f1-60, one rung snaps f55 and drops. f110: cut to billi, lick f125, blank stare, slow blink f165 | 03 | snap f55, lick f125 |
| S4 Cash (12-15s) | terrace | Medium wide: Guttu left, billi centre, driver right | Guttu's foot pushes the pile f1-14. Bundles go in at f20, 32, 44, 56 and lumps slide down. Counter pops in f40, holds to the end. Driver sips, then stops mid-sip f60 | 04 | gulps f20, 32, 44, 56 |
| S5 Pops (15-15.6s) | terrace | Same angle, a step closer | f1-3 everything still. Chain f4, shades f8, hat f12, teeth f16 | none | 4 pops, pitch rising; shutter f4, 8, 12, 16 |
| S6 Shout (15.6-17.2s) | terrace | Low and close, looking up, small shake | Billi swells 1 to 1.8x with overshoot, f1-10, then keeps growing slowly. Guttu slides to the frame edge and squashes f6-12, still smug. The 3D word grows letters f15-45 | 05 | bass hit f1; shutter f1, 16, 32 |
| S7 Burst (17.2-18.5s) | terrace | Hard cut to wide | Notes fire from her mouth f1-39. Driver launched f4, out of frame f16. Guttu lies in front with the chai, one sip f18. Black at f39 | none | CHING x7 from f1, 0.1 s apart (3 frames); thud f20; shutter f1, 14, 27; hard stop f39 |

Guttu is in every ending shot (S4 to S7) and stays clear of the captions and the Reel danger zones.

## Camera flashes (S5 to S7)

White starbursts on the far rooftops and at the frame edges, as if photographers are shooting the billi. S5: one with each bling pop (these are small). S6: f1, f16, f32, each with a quick white light on the billi. S7: f1, f14, f27. Built as simple shapes plus a light. Every flash has a shutter click on the same frame (the maker asked for it): `sounds/shutter.wav`, made in code.

Safety: the bigger flashes in S6 and S7 stay at or under 3 a second, are small and never fill the screen, because fast full-screen flashing can trigger seizures. The S5 bursts are faster, so they stay tiny, with no light change.

## Music

| Part | Where | Feel |
|---|---|---|
| Informational | S1 to the end of S4 | Light and curious: plucked strings, soft ticks, under the voice |
| Silence | S5, first 3 frames, then only the pops | The dip before the drop |
| Rock-pop | Starts exactly on S6 f1, runs to S7 f39 | Heavy distorted guitars, live-style drums, a singable lead. One huge chord on the shout, then fast chugs on the cash burst. Stops dead with the picture |

Files: `sounds/music_info.wav` (104 bpm loop) and `sounds/music_pop.wav` (150 bpm loop, about 14 dB louder). Its fast notes are 0.1 s apart, so CHING plays at 0.1 s too.

The repo font has no ₹ sign, so ₹ needs another font.

Tool work: done.

## Voices

Narrator (Charon, 13% faster) for 01, 03, 04. Clip 05 is the narrator at full shout, recorded separately and played at normal speed so the stretched word isn't rushed. Guttu (Algenib, normal speed) for 02. Try `बिल्ली-ऑनेयर` for the pun and have the maker check that both "billi" and "billionaire" are heard.

## Fact check

Cats' sweet-receptor gene (Tas1r2) has 247 base pairs missing, so no working sweet receptor forms: Li et al., PLoS Genetics, 2005, doi 10.1371/journal.pgen.0010003. ₹100 crore = 1,000,000,000 = 1 billion. "Geela paneer" is a joke.

## Questions for the maker

1. Does the heavier music work? (Made in code by make_music.py, as the maker asked. The storyboard visuals are approved.)

## Suggestions (not used unless the maker says yes)

- None.
