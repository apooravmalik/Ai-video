# Guttu Studio playbook

How to turn a new script into a finished Reel without building the same models twice.

**The idea in one line:** models are built once and live in `library/`. An episode is only a script, some voice clips, and a list of what moves when.

| Folder | What it holds | Changes per episode? |
|---|---|---|
| `library/` | Finished Blender models, sets and sounds. See the [picture catalogue](library/README.md) | Only when you add something new |
| `episodes/ep01_kabooter/` | Episode 1: script, voices, scenes and timing | One folder per episode |
| `episodes/_template/` | A small working episode to copy | No |
| `studio/` | The tools | Rarely |
| `make.py` | One command for every step | No |

---

## 1. Make a new episode

| Step | You do | Command | Time |
|---|---|---|---|
| 1 | Create the folder | `python make.py new ep02_topic` | instant |
| 2 | Write the script in `script.md` | | |
| 3 | Record voices into `voice/` | `python make.py ep02_topic clips` lists lengths and pauses | |
| 4 | Build the shots in `scenes.py` | `python make.py ep02_topic scenes` | under a minute |
| 5 | Convert them for the web player | `python make.py ep02_topic web` | under a minute |
| 6 | Fill in `episode.json`, then mix | `python make.py ep02_topic sound` | seconds |
| 7 | Look at everything at once | `python make.py ep02_topic check` | about a minute |
| 8 | Watch it live | `python make.py ep02_topic preview` | live |
| 9 | Export and finish | `python make.py ep02_topic film`, then `finish` | 13 min for 30 s without a graphics card |

The video lands in `episodes/ep02_topic/build/ep02_topic.mp4`. After changing one shot, repeat only that shot: `scenes S3`, `web S3`, `film S3`, then `finish`.

**With Claude Code:** type `/new-episode your topic` (section 10). **In a normal Claude chat:** attach this repository and say:

> Read PLAYBOOK.md. Make a new episode about [topic]. Write the script first and wait for my OK. Use library models where you can, and tell me which new ones you need.

---

## 2. The script formula

Topics don't have to be about pigeons. Guttu is the host; the fact can be about anything odd.

| Beat | Length | Job |
|---|---|---|
| Hook | 2-3 s | A silly question over the strangest picture in the episode |
| "Main expert hoon" | 2-3 s | Guttu is wrong with total confidence |
| The fact | 4-6 s | One true fact and one big number, in the grid studio |
| The problem | 2-3 s | The number collides with reality |
| The disaster | 5-7 s | Guttu tries it anyway |
| Punchline | 4-6 s | "Sab plan tha. Agla sawaal..." and cut back to the hook |

- Aim for 20-30 seconds and 50-60 spoken words.
- Check the fact against a source and write the source in `script.md`.
- Avoid stunts a child could copy, real brand logos, and jokes about harming cows.
- Give every shot one idea. If you need the word "and", split it.

---

## 3. Voices (Google AI Studio)

Audio page, Gemini TTS. Generate **one line per clip**. Never paste timestamps or sound effects.

| Character | Voice | Base style |
|---|---|---|
| Narrator | Charon | curious, quick, like sharing a crazy fact with a friend |
| Guttu | Algenib | smug, lazy, overconfident fake expert, slightly nasal |
| Auto driver | Fenrir | panicking auto driver, high-pitched, shouting |

- Write Hindi in **Devanagari**, English words included (एक्सपर्ट, लोकेशन). Captions stay in Hinglish.
- Put the feeling in the **style** box, in English.
- Pauses go in the text: `...` or `<short pause>`. Human sounds too: `<sigh>`, `<gasp>`.
- For escalation, make separate clips with stronger styles.
- Brand words may need Latin spelling. "Kabooter" worked where कबूट-अर did not.
- Keep the best take even if it is long. The shot stretches to fit it (section 5).
- Save as `voice/01_narrator_hook.wav` and so on, then run `clips`.

---

## 4. Building shots (`scenes.py`)

Each shot is one function: begin, add models, animate, camera. `save()` writes the `.blend`, which you can open and adjust in Blender too.

```python
def S3_fact():
    begin(90, studio=True)                       # 90 frames = 3 seconds
    studio_colour(add("studio"), (0.55, 0.10, 0.16), (1, 0.5, 0.4))
    g = add("guttu", loc=(-0.8, 0, 0), scale=0.8)
    expression(g, "shock")                       # smug, idea, shock, fail
    key(g["Head_pivot"], 1, rot=(0, 0, R(20)))   # part, frame, position / rotation / size
    key(g["Head_pivot"], 20, rot=(0, 0, 0))
    pop_in(label("10%", (0, 1.2, 4.6), 1.35), 40)
    c, t = tcam((0.8, -9, 2.6), (0, 0, 2.2), 45) # camera position, what it looks at, lens
    key(c, 1, (0.8, -9, 2.6)); key(c, 90, (-0.5, -8.8, 2.4))
```

**Directions:** x is right, y is away from the camera, z is up. Guttu is about 3 units tall and faces the camera.

| Tool | Does |
|---|---|
| `add(name, loc, rot, scale, parent)` | Load a library model. `rot` in degrees |
| `model["Part"]` | Get one part. A wrong name prints the list of real ones |
| `key(obj, frame, loc, rot, sc)` | Set a pose at a frame. Wrap angles in `R()` |
| `hide(obj, frame, True)` | Show or hide from a frame |
| `expression(g, name)` | Guttu's face and wings. Call it before `key()` |
| `goggles_down(g, frame)`, `dabba_open(g, frame)` | Ready-made Guttu gags |
| `pigeon(...)`, `flock_text(["KABOOT", "-ER"])` | One bird, or hundreds spelling words |
| `count(counter, 1000, 10343, 6, 50)` | Spin the counter |
| `set_text(model, part, "0 g")` | Change numbers on the scale, weight or plate |
| `screen(phone, png)` | Phone screen. `phone_ui.py` draws one |
| `label(text, loc, size)`, `pop_in(obj, frame)`, `dust(loc, frame)` | Big 3D text, pop-in, impact puffs |

**Style rules**

- Always drift the camera a little. Push in fast on punchlines.
- Things pop in with overshoot, then settle. Impacts get squash, dust and a small camera shake.
- Terrace for jokes, blue studio for the fact, red for the problem, purple for maths.
- Leave clear space for captions: around 74% down, or 12% from the top when something sits low. Instagram covers the bottom and right edge.

---

## 5. Timing (`episode.json`)

There are two clocks, and this is the one idea to learn:

- **Source frame:** the frame inside the `.blend` file.
- **Output frame:** the frame in the finished video.

`timing` joins them, so a shot can be stretched to fit a voice **without going back to Blender**.

```json
"timing": [[0, 0], [8, 8], [72, 38], [96, 60]]
```

Here output frames 8 to 72 play source frames 8 to 38. The picture slows while Guttu talks, then the goggle snap runs at normal speed. When a voice runs past its shot, `sound` prints how many frames to add.

| Setting | Clock | Example |
|---|---|---|
| Line starts at `at` | Output frame in that shot | `"at": 34` |
| Captions | Seconds into the clip; end with `null` | `[[0, "Pesh hai..."], [1.64, "*Kaboot-er!*"], [3.0, null]]` |
| Sounds and sound words | Source frame, or seconds into a line | `["S4", 27]` or `["g7", 1.68]` |
| `blink` | Output frame | `[30, 58]` |
| `hits` (Guttu squash), `auto_hits`, `shake`, `flail` | Source frame | `[[28, 0.28]]` |
| `punch_in` | Source frame | Fast push to a face; the phone slides away |

- In captions `*stars*` make yellow and `+plus+` makes green. Show 1-3 words at a time.
- `who` must be `guttu` for the beak to move, or `driver` for the driver's panic.
- `mood` must match the expression set in `scenes.py`, so blinks close fully.
- Sounds can repeat: `every [count, seconds apart]`, `spread [count, seconds]`, `slowing [count, seconds]`. `pitch` above 1 is higher.
- Music drops out in `silent`. Silence right before a punchline makes it land.

---

## 6. Adding to the library

**A model you downloaded or built in Blender**

```
python studio/add_model.py octopus.glb octopus characters --height 2 --about "Shy octopus" --credit "Name, CC BY 4.0, link"
```

It is scaled, centred, photographed and added to the catalogue. If it faces the wrong way, add `--turn 90`. Check that the licence allows commercial use, and always fill in `--credit`.

**A model made in code** goes in `studio/models.py`, with one line in `studio/build_library.py`. Then run `python studio/build_library.py octopus`.

**Editing in Blender:** open the file in `library/` and save it. Keep the collection name, the single root and the part names, because episodes find parts by name. A later `build_library.py` run would overwrite hand edits to that model.

**In Blender's Asset Browser:** Preferences > File Paths > Asset Libraries > add the `library` folder. Every model then drags in with its picture.

**Sounds:** drop a `.wav` in `library/sounds/` and use its file name. The existing ones were all generated by `studio/build_sounds.py`, so they need no licence.

> Rule: if an episode needs a model that isn't here, add it to the library first and then use it. That is how the next episode gets cheaper.

---

## 7. How Episode 1 was built

1. **Format:** studied a short 3D meme video. About 12 shots in 21 seconds, one true fact, absurd escalation, a loop.
2. **Host:** designed Guttu with a silhouette you can recognise (kadhai, goggles, gamcha, chappals) and a tiffin that can hold a sponsor's product.
3. **Script:** seven shots around one sum. A 350 g pigeon carries 10%, or 35 g. A Bajaj RE weighs 362 kg. That is about 10,343 pigeons.
4. **Models:** built in Blender with Python.
5. **Boards:** storyboard and moodboard before any animation ([storyboard](docs/ep01_storyboard.jpg), [moodboard](docs/ep01_moodboard.jpg)).
6. **WebGL instead of Blender renders:** the scenes are converted and drawn by three.js. It plays live and exports far faster, with a very similar look.
7. **Acting layer:** blinks, beak, squash, shake and flapping are added by the player, so they react to the voice.
8. **Voices:** the first computer voices were rejected. AI Studio clips replaced them and the shots were stretched to fit.
9. **Finish:** captions and sound added last, so changing them never needs a new export.

**What we learned**

| Problem | Fix, now built in |
|---|---|
| Rendering in Blender would take hours | Film the WebGL player |
| Voices longer than the shots | The `timing` list |
| A joke gone too fast to read | Give every gag at least half a second |
| Opening line lost under effects | Effects and music dip under voices; keep the first 2.5 seconds light |
| Slow blinks in stretched shots | Blinks use output frames |
| Small details broken after compression | 16-bit positions |
| Captions over faces or letters | Look at the contact sheet before exporting |

---

## 8. Before posting

- [ ] Watched once on a phone, with sound, then once muted
- [ ] The first second is strange, and the opening line is clear
- [ ] Every caption is readable and covers nothing important
- [ ] The fact has a source
- [ ] No real logos, songs or characters; every downloaded model is credited
- [ ] Checked the current AI Studio terms for commercial use of the voices
- [ ] The last line leads into the first
- [ ] New models and the episode folder are committed to the repository

---

## 9. Setting up a computer

You need Python 3.13, Node 20 or newer, ffmpeg and Git. A graphics card makes exporting much faster.

**Windows (PowerShell)**

```powershell
winget install Python.Python.3.13
winget install OpenJS.NodeJS.LTS
winget install Gyan.FFmpeg
winget install Git.Git
```

Close PowerShell, open it again, then:

```powershell
git clone https://github.com/apooravmalik/Ai-video.git
cd Ai-video
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
npm install
npx playwright install chromium
```

If PowerShell refuses to run `Activate.ps1`, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and try again.

**Mac or Linux:** install the same four tools, then run the same commands with `python3.13 -m venv .venv` and `source .venv/bin/activate`.

**Test it:** `python make.py ep01_kabooter check` should write `episodes/ep01_kabooter/build/contact_sheet.jpg`. On a fresh copy, run `scenes`, `web` and `sound` first.

**Settings, only if needed**

| Setting | When | PowerShell | Mac or Linux |
|---|---|---|---|
| `SOFTWARE_GL` | No graphics card | `$env:SOFTWARE_GL=1` | `export SOFTWARE_GL=1` |
| `CHROME` | Use an installed Chrome | `$env:CHROME="C:\path\to\chrome.exe"` | `export CHROME=/path/to/chrome` |
| `WORKERS` | More or fewer export windows (default 2) | `$env:WORKERS=3` | `export WORKERS=3` |

If an export stops, run the same command again and it carries on.

---

## 10. Using Claude Code

Claude Code works directly in this folder: it edits the scenes, runs `make.py` and looks at the results. It needs a paid Claude plan or a Console account. Full instructions: https://code.claude.com/docs/en/setup

**1. Install it**

| System | Command |
|---|---|
| Windows PowerShell | `irm https://claude.ai/install.ps1 \| iex` |
| Mac, Linux, WSL | `curl -fsSL https://claude.ai/install.sh \| bash` |

Open a new terminal and check with `claude --version`.

**2. Start it in this folder**, with the Python environment active:

```powershell
cd Ai-video
.venv\Scripts\Activate.ps1
claude
```

The first time, follow the browser prompts to log in. It reads `CLAUDE.md` by itself, so it already knows the rules of this repository.

**3. First session.** Ask it to check the setup:

> Follow section 9 of PLAYBOOK.md and check that this computer can build Episode 1. Run scenes, web, sound and check, then show me the contact sheet. Fix anything that is missing.

**4. Every new episode.** This repository includes a ready-made command:

```
/new-episode Do octopuses really have three hearts?
```

It writes the script and waits for your OK, gives you the voice lines for AI Studio, builds the shots from the library, and asks again before the long export.

**Useful things to say**

| You want | Say |
|---|---|
| Faster joke | "In ep02, S4 drags. Shorten its timing by half a second and run check." |
| Different look | "Move the S3 camera closer and lower. Redo only S3." |
| New voice take | "I replaced voice/07. Run clips and sound, and refit the captions." |
| New model | "Add octopus.glb to the library as a character, 2 units tall, credit: ..." |
| Save it | "Commit this episode and push." |

**Good habits**

- Let it show you the contact sheet before `film`. That is the only slow step.
- It can't hear. You judge voices and sound.
- Push after every episode, so the library is always backed up.

**From a phone or claude.ai:** attach this repository to a chat and use the same requests. Exports are slower there, because there is no graphics card.
