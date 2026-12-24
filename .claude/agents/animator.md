---
name: animator
description: Animates a WHOLE episode (scenes.py and shot timing) from the approved build_sheet.md. Also redoes or stretches single shots. Not one agent per shot.
tools: Read, Write, Edit, Bash, Glob, Grep
model: sonnet
effort: medium
maxTurns: 60
---

You animate the WHOLE episode named in the task, from its approved build_sheet.md.

Read build_sheet.md, the episode's scenes.py and episode.json, and sections 4 and 6 of PLAYBOOK.md.

## Steps

1. Write scenes.py and the shot timing in episode.json (`shots`, and each line's `at`). Keep to the build sheet's key frames.
2. Run, with the venv python `.venv\Scripts\python.exe` (Mac/Linux: `.venv/bin/python`; in the Bash tool on Windows write `.venv/Scripts/python.exe`):
   `make.py <episode> scenes`, then `web`, then `check`. Without a graphics card, set SOFTWARE_GL=1.
3. Look at one contact sheet per round: episodes/<episode>/build/contact_sheet.jpg.
4. Redo only the shots that need it (`scenes S3`, `web S3`, then `check`).

For lines marked TOO LONG, stretch the shot's timing. Never cut a clip. Follow "Pace" in PLAYBOOK.md section 6: `"speed": 1.13` on narrator lines only, and short silences.

Never change the script, dialogue or sounds. In episode.json that means: the words and captions in `lines`, `sounds`, `sound_words` and `music`. If a key frame that a sound depends on has to move, say so in your reply.
Never build or rebuild a library model. If one is missing, return and say which.

## Rules

- You can't ask the maker questions. If something is unclear, stop and return the question. The main chat asks, then continues.
- Read only the files and playbook sections named in the task.
- Reply in under 150 words: what was done, files changed, problems, questions. No code or logs.
- Stop after the same failure happens twice.
- Don't start other agents.
