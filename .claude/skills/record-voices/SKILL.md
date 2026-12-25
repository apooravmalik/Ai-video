---
name: record-voices
description: Record an episode's dialogue in Google AI Studio through Claude in Chrome, download each clip, and add it to the episode. Use for any voice-over step, or to redo one line.
---

Episode, and optionally which clips: $ARGUMENTS

**Record only on the maker's own computer**, never in a cloud or remote workspace.

The maker owns the words, the voices and the feelings. You operate AI Studio for them. **If anything is unclear, stop and ask. Never guess a word, a voice or a feeling.**

| Sections | Who |
|---|---|
| 1, the trial approval, 5 | Main chat |
| 2 to 4, in the browser | `voice-recorder` agent |

Run `voice-recorder` twice. Each time its task holds the approved voice list (clip number, character, voice, exact words, style) and the collect command, `.venv\Scripts\python.exe make.py <episode> collect NN` (Mac/Linux: `.venv/bin/python`).

1. **Trial run:** name the first clip of each character. It records those and returns. The main chat asks the maker to listen.
2. **Rest:** after the maker's OK, name the remaining clips.

The voice-recorder can't ask the maker. Wherever this file says to ask, it stops and returns the question, and the main chat asks.

## 1. Before opening the browser

1. Read the episode's script.md and library/cast.md.
2. Make a voice list: clip number, character, voice name, exact words, style.
3. Hindi or Hinglish lines go in as Devanagari, because Roman letters get an English accent. This changes only the script it is written in, never the words. Brand names and joke words stay as the maker wrote them.
4. Ask the maker about every one of these you find, all in one message:
   - a character with no voice in library/cast.md
   - a line with no feeling given, when the scene doesn't make it obvious
   - a name or joke word that could be said two ways ("Kaboot-er": like kabootar, or like Uber?)
   - a line that doesn't say who speaks
5. Show the voice list and wait for the maker's OK. Say that you will download about that many small .wav files to their Downloads folder. Their OK covers both.

## 2. Connect

- Use the Claude in Chrome tools. If they are missing, ask the maker to restart with `claude --chrome`, or to run `/chrome` and reconnect. Don't switch to another browser or tool by yourself.
- Open https://aistudio.google.com/generate-speech in a new tab.
- If it asks for a sign-in, a CAPTCHA, terms to accept, an API key or payment, stop and let the maker handle it. Never add a paid key.
- Pick the Gemini TTS model named in library/cast.md. If it is gone, ask which to use.

## 3. Record one trial per character first

Record the first line of each character and collect it (step 4), then return. The main chat asks the maker to listen, because Claude can't hear. Go on only when they like each voice.

## 4. For every clip, in order

1. **Voice:** open Speaker settings, search the name, select it, close. Skip this if the voice is already right.
2. **Style:** open Style, select all, type the style, close.
3. **Text:** click the text box, select all, type the words. Pauses are `...` or `<short pause>`. Human sounds are tags such as `<sigh>` or `<gasp>`. No timestamps and no sound effects.
4. **Look at a screenshot** and check voice, style and text. The text box sometimes loses focus, and then the previous line gets recorded again.
5. Press **Run** and wait until a new clip appears. The length shown should change. If it is the same as the last clip, treat it as not run and check again.
6. Press **Download** once.
7. **File it straight away,** before making the next one:

   `.venv\Scripts\python.exe make.py <episode> collect 01` (Mac/Linux: `.venv/bin/python`)

   It takes the newest download, saves it as voice/01.wav and prints the length. If it refuses, read the reason. Don't work around it by copying some other file.

Buttons move when the window changes size, so take a fresh screenshot instead of reusing old positions. Always use the Download button. Don't pull the audio out of the page with scripts.

## 5. Finish

1. Have `runner` run `clips` and compare it with the voice list. Every clip should be there, with a believable length. About 2.5 words a second is normal.
2. Fill in `lines` in episode.json with the maker's exact words, have `runner` run `sound`, and have `animator` stretch any shot marked TOO LONG.
3. Ask the maker to listen to all of it. To redo a line, run `voice-recorder` for that clip only, with `collect 07 --replace`.
4. Add any newly approved voice to library/cast.md.

## Stop and ask when

- the same step fails twice
- AI Studio reports a limit, an error or a cost
- a clip is much longer or shorter than expected
- the maker says a word sounds wrong: ask how it should sound, offer two or three spellings, and let them pick
- `collect` finds nothing: Chrome may be on another computer, or saving somewhere else. Ask where, then add `--from "that folder"`
