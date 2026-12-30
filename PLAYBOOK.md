# Guttu Studio playbook

How to turn the maker's script into a finished Reel without building the same models twice.

**The idea in one line:** the maker brings the script, dialogue and sounds. Claude Code reuses the models in `library/`, builds only what's missing, and animates it.

| Folder | What it holds | Changes per episode? |
|---|---|---|
| `library/` | Finished Blender models, sets and sounds (`sounds/` generated, `sfx/` approved downloads). See the [picture catalogue](library/README.md) | When a script needs something new |
| `episodes/ep01_kabooter/` | Episode 1: script, voices, scenes and timing | One folder per episode |
| `episodes/_template/` | A small working episode to copy | No |
| `studio/` | The tools | Rarely |
| `make.py` | One command for every step | No |

---

## Who does what

| The maker | Claude Code |
|---|---|
| Writes the script | Reads it and never changes it |
| Writes the dialogue, chooses the voices, approves how they sound | Records them in Google AI Studio through Chrome, then matches mouths and captions word for word |
| Chooses the sound effects and music, and where they go | Places them at the right frame, and adds nothing extra |
| Approves the build sheet and the contact sheet | Decides which models to reuse or build, the shots, the cameras and the animation |
| Listens to the final video | Can't hear, so it asks |

If Claude has an idea or spots a problem, it goes under "Suggestions" or "Questions" in `build_sheet.md`. It is not used until the maker says yes.

---

## 1. Make an episode

| Step | Who | What | Command |
|---|---|---|---|
| 1 | Maker | Write the script, in any layout | |
| 2 | Claude | Create the folder and save the script word for word | `python make.py new ep02_name` |
| 3 | Claude | Fill in `build_sheet.md`: models, shots, questions | |
| 4 | Maker | Approve the build sheet | |
| 5 | Claude | Build only the missing models, into `library/` | |
| 6 | Claude | Animate the shots | `scenes`, `web`, `check` |
| 7 | Claude | Record the voices in AI Studio through Chrome. Asks when a word, voice or feeling is unclear | `/record-voices ep02_name` |
| | Maker | Approve one trial line per character. Add any own effects to `sounds/` | |
| 8 | Claude | Fit the shots to the voices, place the sounds | `clips`, `sound`, `check` |
| 9 | Maker | Look, listen, ask for changes | `preview` |
| 10 | Claude | Export | `film`, `finish` |

Every command looks like `python make.py ep02_name scenes`. The video lands in `episodes/ep02_name/build/ep02_name.mp4`. After changing one shot, repeat only that shot: `scenes S3`, `web S3`, `film S3`, then `finish`.

**In Claude Code:** type `/new-episode` and paste your script, or give it a file path. **In a normal Claude chat:** attach this repository and say "Follow PLAYBOOK.md and build this script", then paste it.

---

## 2. For the maker: what to put in the script

Any layout works. The clearer these are, the closer the first version will be:

- **Dialogue:** the exact words and who says them.
- **What we see:** one main action per shot.
- **Sound effects and when:** "crash when the auto lands", "silence, then one plop". Name a sound from `library/sounds/`, or put your own `.wav` in the episode's `sounds/` folder. Your file wins if the names match.
- **Music:** the library loop, your own file, or none.
- **Real sound effects:** list each as time, words and an edit note. You choose them on the sound page (section 13).
- **Anything fixed:** colours, a character, something to avoid.

**Voices:** say who speaks, how they feel, and how to say any odd word. Claude Code then records the lines for you in Google AI Studio (section 7). Prefer your own recordings? Put them in `voice/` as `01.wav`, `02.wav` and so on, and it skips that step. Shots stretch to fit the clips.

**Voices so far** (the full list is in [library/cast.md](library/cast.md))

| Character | Voice | Style |
|---|---|---|
| Narrator | Charon | curious, quick, like sharing a crazy fact with a friend |
| Guttu | Algenib | smug, lazy, overconfident fake expert, slightly nasal |
| Auto driver | Fenrir | panicking auto driver, high-pitched, shouting |

Hindi in Devanagari gave the best pronunciation. Pauses go in the text (`...` or `<short pause>`), feelings in the style box.

---

## 3. For Claude: from script to build sheet

**Step A. List everything visible.** Go line by line. Write down every character, prop, place and on-screen text, including things only implied. "Guttu calls Uber" needs a phone.

**Step B. Decide for each one.** Take the first answer that fits:

| Question | Decision |
|---|---|
| Is it in `library/README.md`? | **Reuse** it with `add()` |
| Is it a library model with a different colour, size, number, screen or expression? | **Restyle** it: `studio_colour`, `set_text`, `screen`, `expression`, `scale` |
| Is it on screen for under a second, far away, or a plain shape? | **Simple shape** in `scenes.py`: `ball`, `box`, `cyl`, `tube`, `label` |
| Does it talk, act, fill the frame, or will it come back? | **Build new**, into the library (section 5) |
| Can it be suggested without showing it? | Ask the maker: shadow, sound, or off-screen reaction |

Guttu appears only if the script includes him. Never swap a character in the script for one that is easier.

**Step C. Cut it into shots.** Start a new shot when the place changes, the speaker changes, or a new main action begins. Most shots last 2 to 5 seconds. Count about 2.5 spoken words a second until the clips arrive.

**Step D. Choose the set and camera.**

| Moment in the script | Set | Camera |
|---|---|---|
| Joke, dialogue, everyday life | `terrace`, or a new set | Medium, slow drift in |
| Fact, number, comparison | `studio` | Straight on, object centred, slow slide |
| Something goes wrong | `studio` in red, or outdoors | Wide enough to see it land, with a small shake |
| High up, flying, falling | `skyline` lowered 9 to 14 units | Below the subject, looking up |
| A claim or a reaction | Any | Fast push to the face, then hold |
| Punchline | Same set as the setup | `punch_in`, or one still frame |

**Step E. Write the build sheet** with frame numbers, for example "auto falls 16 to 28, plank tips 26 to 29, dust 27". Then stop for the maker's OK.

---

## 4. For Claude: how to animate

### The tools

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
| `driver_expression(d, name)` | The driver's face and arms: panic, shock, tired, happy. `arms=False` changes only the face |
| `seat_driver(auto, name)` | Put the driver in an auto, hands on the bars |
| `goggles_down(g, frame)`, `dabba_open(g, frame)` | Ready-made Guttu gags |
| `pigeon(...)`, `flock_text(["KABOOT", "-ER"])` | One bird, or hundreds spelling words |
| `count(counter, 1000, 10343, 6, 50)` | Spin the counter |
| `set_text(model, part, "0 g")` | Change numbers on the scale, weight or plate |
| `screen(phone, png)` | Phone screen. `phone_ui.py` draws one |
| `label(text, loc, size)`, `pop_in(obj, frame)`, `dust(loc, frame)` | Big 3D text, pop-in, impact puffs |

### Recipes

Frames are source frames, 30 per second.

| The script says | Do this |
|---|---|
| Appears, pops up | `pop_in()`: 0 to 115% in 7 frames, settle by 12 |
| Falls and lands | 10 to 14 frames down, land 0.3 too low, bounce once, settle by +8. Add `dust()` and `auto_hits` or `hits` |
| Hit, crash | Squash on the exact frame, camera target moves 0.18, -0.12, 0.06, 0 over 9 frames |
| Thrown, launched | 2 or 3 frames of wind-up the other way, then 10 frames out with spin |
| Flies, floats | Keys every 18 frames, 0.2 to 0.4 up and down, tilt 4 to 8 degrees the opposite way |
| Struggles, panics | Small fast keys every 6 to 8 frames, or `flail` for the driver |
| Looks, turns | Head first, body 4 frames later. Slow turns take 14 or more |
| Thinks, is unsure | Hold still 15 frames, one blink, a small head tilt |
| Talks | Set `who` on the line. The mouth and head move by themselves |
| Counts, grows | `count()`, or scale over 30 frames and overshoot at the end |
| Crowd, flock, many | `pigeon(detail="low")` or copies with different timing. Never all in step |
| Realises, is shocked | 6 to 10 still frames, then change expression in one frame with a cut |
| Silence, awkward pause | Freeze everything except the camera drift |

### The driver

The auto driver is always **`driver_v2`**. `driver` and `driver_full` are old versions, kept only so Episode 1 can be rebuilt.

```python
d = add("driver_v2", loc=(1, 0, 0))
driver_expression(d, "tired")            # before any key()

a = add("auto")
seat_driver(a, "panic")                  # the auto file still has the old driver inside: this swaps him
```

- **Which face:** `tired` before and after Guttu's idea, `shock` when it starts, `panic` while it happens, `happy` only when he wrongly thinks it's over.
- **Moving parts:** head, mouth, eyelids, brows, shoulders, elbows, hips and knees. Bend the elbows and knees when he falls or flies, or he looks stiff.
- **Eyes:** `driver_look(d, x, z)`, or `look=(x, z)` in `driver_expression()`, turns both eyes the same way. Make him look at whoever he is with. Check a close-up: the lid must pass over the pupil, never under it.
- **Blinks:** add `"close": {"driver": 2.9}` beside `blink` for panic and shock, 2.3 for happy, 1.4 for tired.
- **An empty auto:** delete `DRIVER_root` and everything under it, as `bare_auto()` does in Episode 2.
- **Framing:** he is about 1.8 units tall with a big head. Check that his head and hands stay in the picture and never touch or cover Guttu.

### Rules that keep the style

- One main movement at a time. Everything else stays quiet.
- The camera always drifts a little. It moves fast only on a punchline.
- Let every gag stay readable for at least half a second.
- Put a movement 1 or 2 frames before its sound, never after.
- Leave space for captions. **Reel danger zones:** Instagram covers the top 14%, the bottom third and the right-hand button strip. Captions sit between 16% and 68% from the top (`"height"`, usually 0.66, or 0.17 when something sits low), and `"reel_safe": true` in episode.json keeps them 160 px from both sides. Faces and on-screen words stay out of those zones too.
- **Guttu's specs are always down over his eyes** in every new episode: call `goggles_on(g)` in every shot where he appears. `goggles_down()` (the snap gag) is only for rebuilding Episode 1.
- **Shorts too?** `"safe_zone": true` is the stricter box: it moves and shrinks captions to stay inside x 65-888, y 288-1248, clear on both Reels and YouTube Shorts, and draws that box in green on the contact sheet. Use it instead of `reel_safe`. Place 3D text inside the box by hand.
- Look at the contact sheet yourself before showing it. Check cropped heads, captions over faces, objects floating or cutting into each other.

---

## 5. For Claude: building a new model

New models go into `library/` first, so the next script can reuse them.

**House style**

- Rounded, glossy, toy-like. Built from simple shapes with soft edges.
- Big head, about a third of the height. Big white eyes with small pupils. Short limbs.
- One silhouette you recognise in black: a hat, a tool, an odd shape.
- Three main colours at most, plus one bright accent. Matte skin or feathers, shiny metal and plastic.
- About 3 units tall for a main character, facing -y, feet at z = 0.
- An original design. No real brands, logos or known characters.

**Part names matter.** Everything hangs from one empty called `NAME_root`. Anything that will move gets its own empty:

| Empty | What happens by itself |
|---|---|
| `NAME_mouth_pivot` | Opens with the voice when a line has `"who": "name"` (lower case) |
| `NAME_head_pivot` | Bobs with the voice |
| `NAME_lid0_pivot`, `NAME_lid1_pivot` | Close on every `blink`. How far they turn: `"close": {"name": 1.3}` for half-open eyes, about 2.2 for wide-open ones. Check it is a full blink |
| Any other `..._pivot` | Nothing: animate it with `key()` |

Put the mouth pivot at the hinge, so turning it on x opens the jaw. `guttu()` and `drv()` in `studio/models.py` are the examples to follow.

**Check it** in the preview picture, then in one test shot, before building the rest of the episode.

**A model you downloaded or built in Blender**

```
python studio/add_model.py octopus.glb octopus characters --height 2 --about "Shy octopus" --credit "Name, CC BY 4.0, link"
```

It is scaled, centred, photographed and added to the catalogue. If it faces the wrong way, add `--turn 90`. Check that the licence allows commercial use, and always fill in `--credit`.

**A model made in code** goes in `studio/models.py`, with one line in `studio/build_library.py`. Then run `python studio/build_library.py octopus`.

**Editing in Blender:** open the file in `library/` and save it. Keep the collection name, the single root and the part names, because episodes find parts by name. A later `build_library.py` run would overwrite hand edits to that model.

**In Blender's Asset Browser:** Preferences > File Paths > Asset Libraries > add the `library` folder. Every model then drags in with its picture.

**Sounds:** real sound effects come through section 13. The files in `library/sounds/` were all generated by `studio/build_sounds.py`, so they need no licence.

> Rule: if an episode needs a model that isn't here, add it to the library first and then use it. That is how the next episode gets cheaper.

---

## 6. For Claude: timing (`episode.json`)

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
| `speed` | Narrator lines only | `"speed": 1.13` plays the clip 13% faster at the same pitch. Caption times stay as measured on the original clip |
| Captions | Seconds into the clip; end with `null` | `[[0, "Pesh hai..."], [1.64, "*Kaboot-er!*"], [3.0, null]]` |
| Sounds and sound words | Source frame, or seconds into a line | `["S4", 27]` or `["g7", 1.68]` |
| `blink` | Output frame | `[30, 58]` |
| `hits` (Guttu squash), `auto_hits`, `shake`, `flail` | Source frame | `[[28, 0.28]]` |
| `punch_in` | Source frame | Fast push to a face; the phone slides away |

### Pace

The maker found the first cut of Episode 2 (52.7 seconds) too slow and approved a trimmed one (44.9 seconds). Start every episode at the approved pace:

| What | Rule |
|---|---|
| Narrator | `"speed": 1.13`. Shorten the pictures in those shots to match |
| Guttu and other characters | Never sped up. A slow Guttu beside a fast narrator is part of the joke |
| Silence between lines | Usually under 1 second. Up to about 1.6 seconds when something big happens on screen |
| Pause before the punchline | About 1.6 seconds, including Guttu's turn to the camera. Don't cut it shorter |
| After the last line | Under 2 seconds, only for the closing sound |
| Too slow? | Trim silence first, then speed up the narrator. Don't speed up the whole video |

While a character talks, keep that part of `timing` at normal speed, or the mouth and movement look rushed. `sound` prints when every line starts and ends: use it to find long silences before `check`.

- In captions `*stars*` make yellow and `+plus+` makes green. Show 1-3 words at a time.
- `who` is the character's name in lower case: `guttu`, `driver`, or a new one. Use `narr` for a voice we don't see.
- `mood` must match the expression set in `scenes.py`, so blinks close fully.
- Sounds can repeat: `every [count, seconds apart]`, `spread [count, seconds]`, `slowing [count, seconds]`. `pitch` above 1 is higher.
- Music drops out in `silent`, where the maker asks for silence.
- Two pieces of music: `"music": {"tracks": [{"sound": "a", "from": ["S1", 0], "to": ["S5", 0], "gain": 0.9}, ...]}`. Each starts at its first beat and stops dead. `"hard_stop": ["S7", 40]` cuts every sound there.
- Camera flashes: `"flash": [[frame, x, y, size, light]]` in `acting`, x and y from 0 to 1 across the picture. Keep bright ones (light above 0) to 3 a second at most.
- Words that grow: give each later sound word `"pop": false`.
- Black space or another background: `"sky": [0.004, 0.006, 0.02]` in a shot.
- A sky that changes colour inside a shot: `"sky_to": [358, 374, [0.92, 0.36, 0.46]]` in `acting` (from frame, to frame, colour).
- One single take: put everything in one shot function and one entry in `shots`, as in ep12_teri_aankhein.
- Captions can time themselves: write `lines.json` (phrases grouped by pause) and run `python studio/lines.py episodes/<name>` after recording.
- `sounds`, `sound_words` and `music` hold only what the maker asked for.

---

## 7. For Claude: recording the voices

**Record voices only on the maker's own computer**, in their own signed-in Chrome. Never in a cloud or remote workspace.

Run `/record-voices ep02_name`. The exact steps are in `.claude/skills/record-voices/SKILL.md`; follow them in order. In short:

1. Make a voice list from the script and `library/cast.md`. Ask about anything unclear, in one message, and get the maker's OK.
2. Open AI Studio with **Claude in Chrome**, in the maker's own signed-in browser.
3. Record **one trial line per character** and let the maker listen before doing the rest.
4. For each clip: set voice, style and text, check a screenshot, Run, wait, Download.
5. File each clip straight after its download: `python make.py ep02_name collect 01`. It refuses old, repeated or unfinished files, so clips can't get mixed up.
6. Run `clips`, then `sound`, and stretch shots that are too short.

**When in doubt, ask.** A wrong guess wastes a recording and the maker's limit. Never guess a word, a voice, a feeling or a pronunciation. Sign-ins, CAPTCHAs, terms and payments are always for the maker.

To redo one line: `/record-voices ep02_name 07`, and say what was wrong with it.

---

## 8. How Episode 1 was built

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
| Episode 2 felt slow | Shorter silences and a 13% faster narrator, with Guttu at normal speed (section 6, Pace) |

---

## 9. Before posting

- [ ] Watched once on a phone, with sound, then once muted
- [ ] The first second is strange, and the opening line is clear
- [ ] Every caption is readable and covers nothing important
- [ ] The fact has a source
- [ ] No real logos, songs or characters; every downloaded model is credited
- [ ] `credits.txt` is pasted into the YouTube description and the Instagram caption
- [ ] Checked the current AI Studio terms for commercial use of the voices
- [ ] The last line leads into the first
- [ ] New models and the episode folder are committed to the repository

---

## 10. Setting up a computer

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

**Export standard, for every episode:** `finish` writes one MP4 that suits Instagram Reels and YouTube Shorts. The settings are `EXPORT` in studio/captions.py.

| Part | Setting |
|---|---|
| Picture | 1080 x 1920 (9:16), 30 FPS, H.264 High Profile, yuv420p, Rec.709 SDR |
| Bitrate | 10 to 12 Mbps |
| Keyframes | every 2 seconds |
| Sound | AAC stereo, 192 kbps, 48 kHz |
| File | faststart on |

Always export from the filmed 1080p frames, never from an older MP4, so animation and captions stay sharp and the sound stays in sync.

---

## 11. Using Claude Code

Claude Code works directly in this folder: it edits the scenes, runs `make.py` and looks at the results, mostly through the agents in section 12. It needs a paid Claude plan or a Console account. Full instructions: https://code.claude.com/docs/en/setup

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

**3. Connect Chrome, for the voices.** Install the [Claude in Chrome extension](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn) and sign in with the same Claude account. Sign in to [Google AI Studio](https://aistudio.google.com/generate-speech) in that browser too. Then start Claude Code like this:

```powershell
claude --chrome
```

- Use a paid Claude plan and log in with `/login`. An API key doesn't work for Chrome.
- It works on Windows, Mac and Linux, but not inside WSL.
- Run Claude Code **on the same computer** as that Chrome, so the downloads land where it can find them.
- If it can't see the browser, type `/chrome` and choose "Reconnect extension".
- It asks before acting on a new site. Allow aistudio.google.com.

**4. First session.** Ask it to check the setup:

> Follow section 10 of PLAYBOOK.md and check that this computer can build Episode 1. Run scenes, web, sound and check, then show me the contact sheet. Fix anything that is missing.

**5. Every new episode.** This repository includes ready-made commands:

```
/new-episode my_script.md
/record-voices ep02_name
```

You can also paste the script straight after the command. Claude Code saves it untouched, plans which models to reuse or build, and shows you that plan. After your OK it builds and animates, and it asks again before the long export.

**Useful things to say**

| You want | Say |
|---|---|
| Faster shot | "In ep02, S4 drags. Shorten its timing by half a second and run check." |
| Different look | "Move the S3 camera closer and lower. Redo only S3." |
| New sound | "Put my sounds/splash.wav where the bucket falls in S3." |
| New voice take | "/record-voices ep02 07. It sounds too calm, make him panic more." |
| New model | "Add octopus.glb to the library as a character, 2 units tall, credit: ..." |
| Save it | "Commit this episode and push." |

**Good habits**

- Let it show you the contact sheet before `film`. That is the only slow step.
- It can't hear. You judge voices and sound.
- Push after every episode, so the library is always backed up.

**From a phone or claude.ai:** attach this repository to a chat and use the same requests. Exports are slower there, because there is no graphics card. Voice downloads stay on the computer where Chrome runs, so attach those clips to the chat yourself.

---

## 12. Saving usage

The main chat runs on Sonnet (`.claude/settings.json`) and directs. It hands work to four agents in `.claude/agents/`, one at a time.

| Agent | Model | Job | When |
|---|---|---|---|
| `model-maker` | Opus | Builds one new model | Only if the library lacks it. You are told first |
| `animator` | Sonnet | Animates the whole episode, redoes or stretches shots | After you approve the build sheet |
| `voice-recorder` | Sonnet, low effort | Records and files the clips in AI Studio | After you approve the voice list |
| `runner` | Haiku | Runs `make.py` commands | Clips, sound, check, film, finish |

Opus is used only for new models, so reusing the library is the biggest saving.

- Type `/clear` between episodes, so the last one isn't carried along.
- Type `/usage` to see what uses the most.
- Redo single shots, not everything: "Redo only S3."

---

## 13. Sound effects (Openverse)

Openverse is the standard source for sound effects in every new episode. The maker chooses every sound. Claude never picks, and never changes a cue.

| Step | Who | What | Command |
|---|---|---|---|
| 1 | Claude | Copy the maker's cues into `sfx_cues.json`, without adding or dropping any | |
| 2 | Claude | Fetch up to 3 options per cue: `library/sfx/` first, then Openverse | `make.py ep03_name sfx` |
| 3 | Maker | Listen, choose, press "Save picks" | `make.py ep03_name sfx-pick` |
| 4 | Claude | Place them and mix | `make.py ep03_name sound` |
| 5 | Maker | Listen. Paste `credits.txt` when posting | `make.py ep03_name credits` |

Show the maker every gap. If the tool says STOPPED (a 403, 429 or human check), tell the maker and don't retry or get the file another way.

**Rules built into the tool:** CC0 or CC BY only (never NC, ND or SA), no mature results, CC0 first, then shorter, with a pause between requests and saved search results.

**Limit:** without an account, Openverse allows about 10 searches a day, and the tool stops when they run out. Run it again the next day: it only asks for what it doesn't have. For a higher limit, the maker registers once, in their own terminal:

```bash
curl -X POST https://api.openverse.org/v1/auth_tokens/register/ -H "Content-Type: application/json" \
  -d '{"name":"YOUR-UNIQUE-APP-NAME","description":"Sound effect search for my videos","email":"YOUR-EMAIL"}'
```

Then click the link in the email, copy `.env.example` to `.env` and put in the `client_id` and `client_secret` from the reply. The tool signs in by itself. `.env` is never committed, and Claude doesn't need to read it.

**One cue** in `sfx_cues.json`:

```json
{"id": "pop", "time": 8, "at": ["S3", 30], "query": "pop", "max_s": 0.3, "note": "3 times, pitch rising",
 "repeat": [0, 0.3, 0.6], "pitch": [1, 1.25, 1.55]}
```

`at` places the sound, in the same way as section 6, so it moves when the timing moves. `time` is only the script's time.

| Setting | Does |
|---|---|
| `also` | More search words, used if the first find too few |
| `gain`, `fade` | Level (1 is normal), and seconds of fade at the end |
| `skip`, `swell` | Seconds to leave out at the start of a long sound, and seconds of fade in |
| `speed`, `pitch`, `repeat` | Faster at the same pitch; higher or lower; play again after these seconds |
| `cut_others` | Seconds with no music or other effects, from this cue |
| `quiet` | `[before, after]`: silence around the sound |
| `cut_at` | Stop dead here |
| `same_as` | Use another cue's pick |
| `extra` | Sounds the maker named, offered beside the three |

The mix trims silence from the start, fades the tail, brings every effect to the same level and keeps it under the voices. Voices are never cut by a cue.

Only picked sounds are saved in `library/sfx/`, once each, with licence and source in `index.json`. Commit them with the episode.
