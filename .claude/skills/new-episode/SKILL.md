---
name: new-episode
description: Turn the maker's finished script into an animated episode. Works out which library models to reuse, which to build, and how to animate each shot. Does not write scripts, dialogue or sound effects.
---

The maker's input (a script, a file path, or an episode name): $ARGUMENTS

The maker owns the script, dialogue and sound effects. You turn them into shots. Follow "Who decides what" and "The main chat directs" in CLAUDE.md.

You are the director. Hand the work to the agents one at a time. In each task name the episode, the files and the playbook sections to read, and say if there is no graphics card (SOFTWARE_GL=1). If an agent returns a question, ask the maker, then continue it or start it again with the answer. The approvals stay here: build sheet, voice list, trial voices, contact sheet, final export.

1. **Get the script.** If the input has no script, ask for it and stop. Don't write one. Otherwise run `.venv\Scripts\python.exe make.py new epNN_short_name` (Mac/Linux: `.venv/bin/python`) and save the maker's text into script.md word for word.
2. **Read** PLAYBOOK.md section 3 and library/README.md.
3. **Write build_sheet.md** using section 3 of the playbook: every character, prop and set with reuse, restyle, build new or simple shape; then every shot with its set, camera, movement and key frames. List questions and suggestions separately.
4. **Show the maker** a short summary: what is reused, what is new, the questions. Stop for their OK.
5. **Build missing models.** Tell the maker Opus is about to be used, then run `model-maker` once per missing model, one at a time. Show their preview pictures.
6. **Fill in episode.json** with the maker's exact words (`lines`) and only the sounds, sound words and music they listed, on the build sheet's frames. Sound effects go in sfx_cues.json and follow PLAYBOOK.md section 13 (`sfx`, then the maker picks on `sfx-pick`). The episode's sounds/ folder and library/sounds/ are for files the maker names.
7. **Animate:** run `animator` once for the whole episode.
8. **Record the voices** by following .claude/skills/record-voices/SKILL.md (you make the list, `voice-recorder` uses the browser). Skip the recording if the maker already put clips in voice/.
9. **Fit the voices.** Have `runner` run `clips`. Set the caption times in episode.json from it, then have `runner` run `sound`. For lines marked TOO LONG, have `animator` stretch those shots. Then `runner` runs `sound` and `check`.
10. **Show the contact sheet** and offer `preview`. Ask them to listen, because you can't hear. For changes, send `animator` only the shots that need them. After their OK for the export, have `runner` run `film`, then `finish`.
11. **Commit** the episode and any new models. Push only if asked.
