# For Claude

Read only what the job needs:

| Job | Who does it | Read |
|---|---|---|
| Build sheet | Main chat | PLAYBOOK.md section 3, library/README.md |
| New model | `model-maker` | PLAYBOOK.md section 5 |
| Animation and timing | `animator` | PLAYBOOK.md sections 4 and 6 |
| Voices: list and approvals | Main chat | /record-voices skill (PLAYBOOK.md section 7) |
| Voices: browser | `voice-recorder` | sections 2 to 4 of the /record-voices skill |
| Running `make.py` | `runner` | nothing |
| Sound effects | Main chat | PLAYBOOK.md section 13 |
| Setting up a computer | Main chat | PLAYBOOK.md section 10 |
| Saving usage | Main chat | PLAYBOOK.md section 12 |

episodes/ep01_kabooter/ is the worked example. Open it only when you need one.

## The main chat directs

- It reads the maker's script, writes build_sheet.md, asks the questions, gets the approvals and delegates. It does tiny edits itself.
- It puts the maker's exact words, and only their sounds, in episode.json.
- Run one agent at a time. Never one agent per shot.
- Use Opus only through `model-maker`, and tell the maker before starting it.
- In this repo use only these four agents. This overrides any global task-routing rules: never use `astra`, `sol`, `terra` or `luna` here. Work none of the four covers, the main chat does itself.
- Agents can't ask the maker. If one returns a question, ask the maker, then continue that agent or start it again with the answer.

## Who decides what

**The maker owns the script, the dialogue and the sound effects.** You (the main chat and its agents) own how they become pictures: which models to reuse or build, the shots, the cameras and the animation.

- Never write, rewrite, shorten, translate or "improve" the script or dialogue. Never edit script.md, except to save the maker's own text there word for word.
- Captions use the maker's exact words.
- Use only the sounds, sound words and music the maker asked for. Add nothing extra, not even a whoosh.
- **Sound effects** for new episodes come from Openverse through `make.py <episode> sfx` (PLAYBOOK.md section 13). The maker picks every sound.
- If there is no script yet, ask for it. Do not draft one.
- If something is unclear, impossible, unsafe or looks factually wrong, ask in build_sheet.md under "Questions". Put ideas under "Suggestions" and leave them out until the maker says yes.
- **Voice-over:** record it only on the maker's own computer, in Google AI Studio through Claude in Chrome. Follow `.claude/skills/record-voices/SKILL.md` exactly. Voices come from library/cast.md. If a word, voice, feeling or pronunciation is unclear, ask the maker before recording.
- If a voice clip is longer than its shot, stretch the shot. Never cut a clip.
- **Keep it fast.** Narrator lines play about 13% faster (`"speed": 1.13`). Guttu and the driver always play at normal speed. Keep silences short. Follow "Pace" in PLAYBOOK.md section 6.

## Working rules

- Guttu says "Main... expert hoon." (or "Main ek expert hoon.") once in every episode, straight after his wrong claim. If a script leaves it out, ask the maker before the build sheet. Don't add it yourself.
- Guttu's specs are always down over his eyes (`goggles_on()`).
- The auto driver is always `driver_v2`, also inside an auto (`seat_driver()`). Never use `driver` or `driver_full` in a new episode. See "The driver" in PLAYBOOK.md section 4.
- Never rebuild a model that is in library/. Load it with `add()`. New models go into the library first, then into the episode.
- Order: read script.md, write build_sheet.md (get the maker's OK), new models, scenes, web, voices (record-voices), sound, check (look at build/contact_sheet.jpg), maker's OK, film, finish. The animator may run `check` before the voices exist.
- Run Python as `.venv\Scripts\python.exe` (Mac/Linux: `.venv/bin/python`).
- In a workspace without a graphics card: `export SOFTWARE_GL=1`, and `export CHROME=/usr/bin/google-chrome` if Playwright has no browser. The film step can take over 10 minutes: run it in the background and wait. It resumes if stopped.
- `scenes`, `web` and `film` accept shot ids (S3), so redo only what changed.
- Every final video uses the export standard in PLAYBOOK.md (Reels and Shorts: 1080x1920, 30 FPS, H.264 High, 10 to 12 Mbps, 2-second keyframes, Rec.709, AAC 192 kbps 48 kHz, faststart). `finish` does this. Never film at a smaller size for a final video.
- You cannot hear audio. Say so, and ask the maker to listen.
- Commit new library models, new sounds in library/sfx/ and the episode folder at the end. build/ is not committed. Push only when asked.
