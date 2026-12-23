---
name: new-episode
description: Turn the maker's finished script into an animated episode. Works out which library models to reuse, which to build, and how to animate each shot. Does not write scripts, dialogue or sound effects.
---

The maker's input (a script, a file path, or an episode name): $ARGUMENTS

The maker owns the script, dialogue and sound effects. You turn them into shots. Follow "Who decides what" in CLAUDE.md.

1. **Get the script.** If the input has no script, ask for it and stop. Don't write one. Otherwise run `python make.py new epNN_short_name` and save the maker's text into script.md word for word.
2. **Read** PLAYBOOK.md sections 3 to 6, library/README.md, and episodes/ep01_kabooter/.
3. **Write build_sheet.md** using section 3 of the playbook: every character, prop and set with reuse, restyle, build new or simple shape; then every shot with its set, camera, movement and key frames. List questions and suggestions separately.
4. **Show the maker** a short summary: what is reused, what is new, the questions. Stop for their OK.
5. **Build missing models** into library/ (section 5). Show their preview pictures.
6. **Animate** in scenes.py (section 4). Run `scenes`, `web`, `check` and look at build/contact_sheet.jpg yourself. Fix what looks wrong.
7. **Record the voices** in Google AI Studio with Claude in Chrome: follow .claude/skills/record-voices/SKILL.md. Skip this if the maker already put clips in voice/. Sound effects come from the script, the episode's sounds/ folder or library/sounds/. Run `clips`, then fill in episode.json with their exact words and only the sounds they listed. Run `sound` and fix every line marked TOO LONG by stretching the shot.
8. **Show the contact sheet** and offer `preview`. Ask them to listen, because you can't hear. After their OK: `film`, then `finish`.
9. **Commit** the episode and any new models. Push only if asked.
