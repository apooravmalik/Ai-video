# For Claude

Read PLAYBOOK.md first, then library/README.md, then episodes/ep01_kabooter/ as the worked example.

- Never rebuild a model that is in library/. Load it with `add()`. New models go into the library first, then into the episode.
- Order: script (get the user's OK), voices, scenes, web, sound, check (look at build/contact_sheet.jpg), film, finish.
- In a workspace without a graphics card: `export SOFTWARE_GL=1`, and `export CHROME=/usr/bin/google-chrome` if Playwright has no browser. The film step can take over 10 minutes: run it in the background and wait. It resumes if stopped.
- `scenes`, `web` and `film` accept shot ids (S3), so redo only what changed.
- You cannot hear audio. Say so, and ask the user to listen.
- The user picks the voices in Google AI Studio and sends the clips.
- Commit new library models and the episode folder at the end. build/ is not committed.
