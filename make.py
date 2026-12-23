"""Guttu Studio: one command for every step of an episode.

    python make.py new ep02_my_topic         start an episode from the template
    python make.py ep02_my_topic clips       list voice clip lengths and pauses
    python make.py ep02_my_topic scenes      build scenes/*.blend from the library      (add S3 for one shot)
    python make.py ep02_my_topic web         convert the scenes for the web player      (add S3 for one shot)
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
        if s == "clips":
            run(PY, "studio/audio.py", ep.dir, "--clips")
        elif s == "scenes":
            run(PY, ep.dir / "scenes.py", *only)
        elif s == "web":
            run(PY, "studio/export_web.py", ep.dir, *only)
            run("node", "studio/compress.mjs", ep.build / "web/m")
            player_files(ep)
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
