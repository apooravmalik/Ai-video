# For Claude

Read PLAYBOOK.md first, then library/README.md, then episodes/ep01_kabooter/ as the worked example.

## Who decides what

**The maker owns the script, the dialogue and the sound effects.** You own how they become pictures: which models to reuse or build, the shots, the cameras and the animation.

- Never write, rewrite, shorten, translate or "improve" the script or dialogue. Never edit script.md, except to save the maker's own text there word for word.
- Captions use the maker's exact words.
- Use only the sounds, sound words and music the maker asked for. Add nothing extra, not even a whoosh.
- If there is no script yet, ask for it. Do not draft one.
- If something is unclear, impossible, unsafe or looks factually wrong, ask in build_sheet.md under "Questions". Put ideas under "Suggestions" and leave them out until the maker says yes.
- **Voice-over:** record it in Google AI Studio through Claude in Chrome. Follow `.claude/skills/record-voices/SKILL.md` exactly. Voices come from library/cast.md. If a word, voice, feeling or pronunciation is unclear, ask the maker before recording.
- If a voice clip is longer than its shot, stretch the shot. Never cut or speed up the clip.

## Working rules

- Never rebuild a model that is in library/. Load it with `add()`. New models go into the library first, then into the episode.
- Order: read script.md, write build_sheet.md (get the maker's OK), new models, scenes, web, voices (record-voices), sound, check (look at build/contact_sheet.jpg), maker's OK, film, finish.
- In a workspace without a graphics card: `export SOFTWARE_GL=1`, and `export CHROME=/usr/bin/google-chrome` if Playwright has no browser. The film step can take over 10 minutes: run it in the background and wait. It resumes if stopped.
- `scenes`, `web` and `film` accept shot ids (S3), so redo only what changed.
- You cannot hear audio. Say so, and ask the maker to listen.
- Commit new library models and the episode folder at the end. build/ is not committed. Push only when asked.
