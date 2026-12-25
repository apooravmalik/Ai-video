"""Guttu Studio: one command for every step of an episode.

    python make.py new ep02_my_topic         start an episode from the template
    python make.py ep02_my_topic collect 01  file the newest AI Studio download as voice/01.wav
    python make.py ep02_my_topic clips       list voice clip lengths and pauses
    python make.py ep02_my_topic scenes      build scenes/*.blend from the library      (add S3 for one shot)
    python make.py ep02_my_topic web         convert the scenes for the web player      (add S3 for one shot)
    python make.py ep02_my_topic sfx         fetch 3 sound options for each cue in sfx_cues.json
    python make.py ep02_my_topic sfx-pick    the page where the maker listens and saves picks
    python make.py ep02_my_topic credits     write credits.txt from the picks
    python make.py ep02_my_topic sound       mix voices, effects and music
    python make.py ep02_my_topic check       quick contact sheet of the whole episode
    python make.py ep02_my_topic preview     play it live in your browser
    python make.py ep02_my_topic film        export every 1080p frame                   (add S3 to redo one shot)
    python make.py ep02_my_topic finish      add captions and sound: the finished video
    python make.py ep02_my_topic all         scenes, web, sound, film, finish

Machine settings: CHROME=/path/to/chrome, SOFTWARE_GL=1 (no graphics card), WORKERS=2.
"""

import json, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "studio"))
PY = sys.executable


def run(*cmd):
    if subprocess.run([str(c) for c in cmd], cwd=ROOT).returncode:
        raise SystemExit(f"This step failed: {' '.join(map(str, cmd))}")


def player_files(ep):
    from captions import events

    web = ep.build / "web"
    web.mkdir(exist_ok=True)
    for f in ("index.html", "player.js"):
        shutil.copy(ROOT / "studio/player" / f, web / f)
    shutil.copy(ep.dir / "episode.json", web / "episode.json")
    (web / "captions.json").write_text(json.dumps({"items": events(ep)}))


def film(ep, folder, w, h, step, start=0, end=None):
    end = end or ep.frames
    n = max(1, int(os.environ.get("WORKERS", "2")))
    size = -(-(end - start) // n)
    size += -size % step
    jobs = [
        subprocess.Popen(
            [
                "node",
                "studio/film.mjs",
                str(ep.dir),
                str(ep.build / folder),
                str(w),
                str(h),
                str(step),
                str(start + i * size),
                str(min(end, start + (i + 1) * size)),
            ],
            cwd=ROOT,
        )
        for i in range(n)
    ]
    if any([j.wait() for j in jobs]):
        raise SystemExit("Filming stopped early. Run the same command again: it carries on from where it stopped.")


def collect(ep, args):
    """File the newest voice download as voice/<clip>.wav. Refuses anything old, already filed or unfinished."""
    import argparse, hashlib, time, wave

    p = argparse.ArgumentParser(prog="make.py <episode> collect")
    p.add_argument("clip", help="clip number from the script, such as 01")
    p.add_argument("--from", dest="folder", type=Path, default=Path.home() / "Downloads")
    p.add_argument("--replace", action="store_true", help="record this line again")
    p.add_argument("--minutes", type=float, default=5, help="how recent the download must be")
    a = p.parse_args(args)
    to = ep.dir / "voice" / f"{Path(a.clip).stem}.wav"
    if to.exists() and not a.replace:
        raise SystemExit(f"{to.name} already exists. Add --replace to record it again.")
    if not a.folder.is_dir():
        raise SystemExit(f"No folder {a.folder}. Ask the maker where Chrome saves files, then use --from.")
    if list(a.folder.glob("*.crdownload")):
        time.sleep(3)
    found = sorted(a.folder.glob("*.wav"), key=lambda f: f.stat().st_mtime)
    if not found:
        raise SystemExit(f"No .wav files in {a.folder}. Is Chrome on this computer, and saving here?")
    new, age = found[-1], (time.time() - found[-1].stat().st_mtime) / 60
    if age > a.minutes:
        raise SystemExit(f"The newest .wav ({new.name}) is {age:.0f} minutes old, so this download did not arrive. Check Chrome.")
    mark = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
    same = [f.name for f in to.parent.glob("*.wav") if mark(f) == mark(new)]
    if same:
        raise SystemExit(f"{new.name} is already filed as {same[0]}. The new clip was not downloaded. Check AI Studio.")
    try:
        with wave.open(str(new)) as w:
            seconds = w.getnframes() / w.getframerate()
    except (wave.Error, EOFError):
        raise SystemExit(f"{new.name} is not finished or is not a WAV file. Wait a moment and try again.")
    to.parent.mkdir(exist_ok=True)
    shutil.copy2(new, to)
    print(f"Saved voice/{to.name}  {seconds:.2f}s  (from {new.name})")


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    name, step, only = sys.argv[1], sys.argv[2], sys.argv[3:]
    if name == "new":
        to = ROOT / "episodes" / step
        shutil.copytree(ROOT / "episodes/_template", to)
        return print(f"Created {to.relative_to(ROOT)}. The maker fills in script.md first.")
    from timeline import Episode

    ep = Episode(ROOT / "episodes" / name)
    steps = ["scenes", "web", "sound", "film", "finish"] if step == "all" else [step]
    for s in steps:
        print(f"== {s}")
        if s == "collect":
            collect(ep, only)
        elif s == "clips":
            run(PY, "studio/audio.py", ep.dir, "--clips")
        elif s == "scenes":
            run(PY, ep.dir / "scenes.py", *only)
        elif s == "web":
            run(PY, "studio/export_web.py", ep.dir, *only)
            run("node", "studio/compress.mjs", ep.build / "web/m")
            player_files(ep)
        elif s == "sfx":
            run(PY, "studio/sfx.py", ep.dir)
        elif s == "sfx-pick":
            run(PY, "studio/sfx_page.py", ep.dir)
        elif s == "credits":
            run(PY, "studio/sfx.py", ep.dir, "--credits")
        elif s == "sound":
            run(PY, "studio/audio.py", ep.dir)
            player_files(ep)
        elif s == "check":
            from captions import sheet

            player_files(ep)
            shutil.rmtree(ep.build / "check", ignore_errors=True)
            film(ep, "check", 270, 480, 10)
            sheet(ep)
        elif s == "preview":
            player_files(ep)
            print("Open http://localhost:8000   (Ctrl+C to stop)")
            subprocess.run([PY, "-m", "http.server", "8000", "-d", str(ep.build / "web")])
        elif s == "film":
            player_files(ep)
            if only:
                for shot in only:
                    a = round(ep.start[shot] * ep.fps)
                    for g in range(a, a + ep.length[shot]):
                        (ep.build / f"frames/{g:04d}.jpg").unlink(missing_ok=True)
                    film(ep, "frames", 1080, 1920, 1, a, a + ep.length[shot])
            else:
                # frames are numbered along the whole episode, so a new timeline needs new frames
                stamp, now = ep.build / "frames/timing.json", json.dumps([[k, v["timing"]] for k, v in ep.shots.items()])
                if stamp.exists() and stamp.read_text() != now:
                    print("Timing changed since the last export, so every frame is made again.")
                    shutil.rmtree(ep.build / "frames")
                (ep.build / "frames").mkdir(exist_ok=True)
                stamp.write_text(now)
                film(ep, "frames", 1080, 1920, 1)
        elif s == "finish":
            from captions import finish

            finish(ep, f"{name}.mp4")
        else:
            raise SystemExit(__doc__)


main()
