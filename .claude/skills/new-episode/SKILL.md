---
name: new-episode
description: Make a new Guttu episode from a topic or script, from the first idea to the finished Reel, using the model library in this repository.
---

Make a new episode about: $ARGUMENTS

1. Read PLAYBOOK.md, library/README.md and episodes/ep01_kabooter/ (script.md, scenes.py, episode.json).
2. Run `python make.py new epNN_short_name`, using the next free number.
3. Write script.md: the hook question, one true fact with a source, the disaster, and a last line that leads back to the hook. List which library models each shot uses and which new ones are needed. **Stop and wait for the user's OK.**
4. Give the user the voice table for Google AI Studio (Devanagari text, English style, voice name). Ask for the clips in the episode's voice/ folder. Carry on with the shots while waiting.
5. Add any missing model to library/ first, then build the shots in scenes.py. Run `scenes`, `web`, `check`, and look at build/contact_sheet.jpg.
6. When the clips arrive: `clips`, set `at`, `timing` and `captions` in episode.json, `sound`, `check`. Fix every line marked TOO LONG.
7. Show the user the contact sheet and offer `preview`. After their OK: `film`, then `finish`.
8. Say you can't hear audio, and ask them to listen before posting.
9. Commit the episode folder and any new library models. Push only if the user asks.
