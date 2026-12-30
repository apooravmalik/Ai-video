"""Mix voices, effects and music, and write the beak movement for the player.

Usage: python studio/audio.py episodes/<name>          mix
       python studio/audio.py episodes/<name> --clips  list voice clip lengths and pauses
"""

import json, subprocess, sys
import numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import resample_poly, butter, sosfilt
from timeline import Episode

SR = 48000
SOUNDS = Path(__file__).resolve().parent.parent / "library/sounds"


def load(path):
    y, r = sf.read(path)
    y = y.mean(1) if y.ndim > 1 else y
    return resample_poly(y, SR, r) if r != SR else y


def faster(y, k):
    """Speed up a voice without changing its pitch."""
    cmd = f"ffmpeg -v error -f f32le -ar {SR} -ac 1 -i - -af atempo={k} -f f32le -".split()
    return np.frombuffer(subprocess.run(cmd, input=y.astype("<f4").tobytes(), stdout=subprocess.PIPE, check=True).stdout, "<f4").astype(float)


def speech(y, floor=0.05):
    """Start and end of each stretch of speech, in seconds."""
    h = SR // 100
    e = np.array([np.sqrt(np.mean(y[i : i + h] ** 2)) for i in range(0, len(y) - h, h)])
    on, out, i = e > max(0.012, floor * e.max()), [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j : j + 12].any():
                j += 1
            out.append((round(i / 100, 2), round(j / 100, 2)))
            i = j
        else:
            i += 1
    return out


def clips(ep):
    for f in sorted((ep.dir / "voice").glob("*.wav")):
        y = load(f)
        print(f"{f.name:28s} {len(y) / SR:5.2f}s   speech at {speech(y)}")


def cue_sounds(ep, n):
    """Effects from sfx_cues.json and the maker's picks. Returns them and a 0-1 mask that hushes everything but voices."""
    bus, hush = np.zeros(n), np.ones(n)
    if not (ep.dir / "sfx_cues.json").exists():
        return bus, hush
    cues = {c["id"]: c for c in json.loads((ep.dir / "sfx_cues.json").read_text(encoding="utf8"))["cues"]}
    picks_file = ep.dir / "sfx_picks.json"
    picks = json.loads(picks_file.read_text()) if picks_file.exists() else {}
    index = SOUNDS.parent / "sfx/index.json"
    files = {e["id"]: index.parent / e["file"] for e in json.loads(index.read_text(encoding="utf8"))} if index.exists() else {}

    def quieten(a, b):
        hush[max(0, int(a * SR)) : max(0, int(b * SR))] = 0

    spans = []
    for c in cues.values():
        t = ep.time(c["at"])
        if "cut_others" in c:  # seconds of everything else to drop, from this cue on
            quieten(t, t + c["cut_others"])
        if "quiet" in c:  # [seconds before, seconds after]
            quieten(t - c["quiet"][0], t + c["quiet"][1])
        pick = picks.get(c.get("same_as", c["id"]))
        if not pick:
            print(f"  no sound picked for cue {c['id']}")
            continue
        y = load(files[pick])[int(c.get("skip", 0) * SR) :]  # "skip": seconds to leave out at the start of a long sound
        y = y[np.argmax(np.abs(y) > 0.05 * np.abs(y).max()) :]  # no silence at the start
        if c.get("speed", 1) != 1:
            y = faster(y, c["speed"])
        y = y[: int(c["max_s"] * SR)]
        # even loudness: the loudest 50 ms of every effect lands on the same level, well under the voices
        w = min(len(y), SR // 20)
        y = y * (0.09 * c.get("gain", 1) / max(np.sqrt(np.convolve(y**2, np.ones(w) / w, "valid").max()), 1e-6))
        k = min(len(y), int(c.get("swell", 0) * SR))
        y[:k] *= np.linspace(0, 1, k)  # "swell": seconds to fade in
        k = min(len(y), int(c.get("fade", 0.15) * SR))
        y[len(y) - k :] *= np.linspace(1, 0, k)
        for delay, pitch in zip(c.get("repeat", [0]), c.get("pitch", [1] * len(c.get("repeat", [0])))):
            z = np.interp(np.arange(0, len(y) - 1, pitch), np.arange(len(y)), y)
            i = max(0, int((t + delay) * SR))
            end = min(n, i + len(z))
            if "cut_at" in c:  # stop dead, mid-sound
                end = min(end, int(ep.time(c["cut_at"]) * SR))
            if end > i:
                spans.append((c, i, z[: end - i]))
    for c, i, z in spans:
        # a cue that cuts or surrounds itself with silence is the one thing still heard
        keep = 1 if "cut_others" in c or "quiet" in c else hush[i : i + len(z)]
        bus[i : i + len(z)] += z * keep
    return bus, hush


def mix(ep):
    n = int(SR * ep.seconds)
    rng = np.random.default_rng(1)
    voice, fx, music = np.zeros(n), np.zeros(n), np.zeros(n)
    talk, late = {s: {} for s in ep.shots}, []

    # voices: even loudness, then the same clip drives the beak
    for k, l in ep.lines.items():
        path = ep.dir / l["file"]
        if not path.exists():
            print(f"  missing voice: {path}")
            # until it is recorded, move the mouth in time with the captions
            row = talk[l["shot"]].setdefault(l["who"], [0] * (ep.length[l["shot"]] + 2))
            for (t0, words), (t1, _) in zip(l["captions"], l["captions"][1:]):
                for j in range(int(t0 * ep.fps), int((min(t1, t0 + 0.11 * len(words or "")) - 0.06) * ep.fps)):
                    if words and round(l["at"]) + j < len(row):
                        row[round(l["at"]) + j] = round(0.15 + 0.75 * abs(np.sin(j * 0.42)), 2)
            continue
        y = sosfilt(butter(2, 80, "high", fs=SR, output="sos"), load(path))
        if l.get("speed", 1) != 1:
            y = faster(y, l["speed"])
        if l.get("muffled"):  # head in the sand
            y = sosfilt(butter(4, 650, "low", fs=SR, output="sos"), y)
        loud = y[np.abs(y) > 0.02]
        y = y / np.sqrt(np.mean(loud**2)) * 0.17 * l.get("gain", 1)
        for a, b, g in l.get("quieten", []):
            y[int(a * SR) : int(b * SR)] *= g
        y = np.tanh(y * 1.4) / 1.4
        y[-600:] *= np.linspace(1, 0, 600)
        t, shot = ep.line_time(k), l["shot"]
        i = int(t * SR)
        end, stop = t + speech(y)[-1][1], ep.start[shot] + ep.length[shot] / ep.fps
        print(
            f"  {k:5s} {l['who']:7s} {t:6.2f} - {end:6.2f}s   shot {shot} ends {stop:6.2f}s{'   << TOO LONG' if end > stop + 0.1 else ''}"
        )
        if end > stop + 0.1:
            late.append((k, shot, round((end - stop) * ep.fps) + 3))
        y = y[: n - i]
        voice[i : i + len(y)] += y
        h = SR // ep.fps
        e = np.array([np.sqrt(np.mean(y[j * h : (j + 1) * h] ** 2)) for j in range(len(y) // h)])
        e = np.convolve(np.clip((e / np.percentile(e, 88) - 0.06) / 0.94, 0, 1), [0.2, 0.6, 0.2], "same")
        row = talk[shot].setdefault(l["who"], [0] * (ep.length[shot] + 2))
        for j, x in enumerate(e):
            if round(l["at"]) + j < len(row):
                row[round(l["at"]) + j] = round(float(x), 2)

    # effects
    def put(name, t, gain, pitch):
        own = ep.dir / "sounds"  # the maker's own files come first
        files = sorted(own.glob(f"{name}.wav")) or sorted(SOUNDS.glob(f"{name}.wav")) or sorted(SOUNDS.glob(f"{name}_[0-9].wav"))
        if not files:
            raise SystemExit(f"No sound called {name!r} in the episode's sounds/ folder or library/sounds/")
        y = load(files[rng.integers(len(files))]) * 2
        if pitch != 1:
            y = np.interp(np.arange(0, len(y) - 1, pitch), np.arange(len(y)), y)
        i = max(0, int(t * SR))
        y = y[: max(0, n - i)]
        fx[i : i + len(y)] += y * gain

    for s in ep.d.get("sounds", []):
        t0, g, p = ep.time(s["at"]), s.get("gain", 0.5), s.get("pitch", 1)
        if "every" in s:  # [how many, seconds apart]
            times = [t0 + i * s["every"][1] for i in range(s["every"][0])]
        elif "spread" in s:  # [how many, over how many seconds]
            times = list(t0 + rng.uniform(0, s["spread"][1], s["spread"][0]))
        elif "slowing" in s:  # [how many, over how many seconds]
            times = [t0 + s["slowing"][1] * (i / s["slowing"][0]) ** 1.35 for i in range(s["slowing"][0])]
        else:
            times = [t0]
        for t in times:
            put(s["sound"], t, g * (rng.uniform(0.6, 1) if "spread" in s else 1), p)

    # music, with gaps for the jokes
    m = ep.d.get("music", {})
    if m.get("sound"):
        own = ep.dir / "sounds" / f"{m['sound']}.wav"
        loop = load(own if own.exists() else SOUNDS / f"{m['sound']}.wav")
        level = 0.03 * m.get("gain", 1) / np.sqrt(np.mean(loop**2))
        if "start" in m:  # plays from the loop's first beat at "start", and stops dead at "end"
            i, j = int(ep.time(m["start"]) * SR), int(ep.time(m["end"]) * SR) if "end" in m else n
            music[i:j] = np.resize(loop, j - i) * level
        else:
            music = np.resize(loop, n) * level
        gate, ramp = np.ones(n), int(0.06 * SR)
        for a, b in m.get("silent", []):
            gate[max(0, int(ep.time(a) * SR)) : int(ep.time(b) * SR)] = 0
        for a, b, g in m.get("softer", []):
            gate[int(ep.time(a) * SR) : int(ep.time(b) * SR)] *= g
        c = np.cumsum(np.pad(gate, (ramp, 0), mode="edge"))
        music *= (c[ramp:] - c[:-ramp]) / ramp

    # "tracks": several pieces, each {"sound", "from", "to", "gain", "duck"}. A track starts at its first sample and stops dead.
    tracks = []
    for k in m.get("tracks", []):
        own = ep.dir / "sounds" / f"{k['sound']}.wav"
        loop = load(own if own.exists() else SOUNDS / f"{k['sound']}.wav")
        a, b = max(0, int(ep.time(k["from"]) * SR)), min(n, int(ep.time(k["to"]) * SR))
        y = np.resize(loop, b - a) / np.sqrt(np.mean(loop**2)) * 0.03 * k.get("gain", 1)
        y[-240:] *= np.linspace(1, 0, 240)
        tracks.append((a, b, y, k.get("duck", 0.55)))

    e = np.clip(np.sqrt(np.convolve(voice**2, np.ones(4800) / 4800, "same")) / 0.06, 0, 1)
    music *= 1 - 0.55 * e
    for a, b, y, duck in tracks:
        music[a:b] += y * (1 - duck * e[a:b])
    fx = np.tanh(fx * 0.9) * 0.30 * (1 - 0.6 * e)
    cue, hush = cue_sounds(ep, n)
    fx, music = fx * hush, music * hush
    fx = fx + np.tanh(cue * 2) / 2 * (1 - 0.5 * e)
    body, wide = voice * 1.15 + fx + music, np.roll(fx, int(0.012 * SR)) * 0.18
    o = np.stack([np.tanh(body + wide), np.tanh(body - wide)], 1)
    o *= 0.89 / max(np.abs(o).max(), 1e-6)
    if "hard_stop" in ep.d:  # everything stops dead here, ringing tails too
        i = int(ep.time(ep.d["hard_stop"]) * SR)
        o[max(0, i - 240) : i] *= np.linspace(1, 0, min(i, 240))[:, None]
        o[i:] = 0
    o[-600:] *= np.linspace(1, 0, 600)[:, None]
    sf.write(ep.build / "mix.wav", o, SR)
    (ep.build / "web").mkdir(exist_ok=True)
    sf.write(ep.build / "web/mix.wav", o, SR, subtype="PCM_16")
    (ep.build / "web/talk.json").write_text(json.dumps(talk))
    print(f"  mixed {ep.seconds:.1f}s")
    for k, shot, extra in late:
        print(f"  FIX: line {k} runs past shot {shot}. Add about {extra} output frames to that shot's timing.")


if __name__ == "__main__":
    e = Episode(sys.argv[1])
    clips(e) if "--clips" in sys.argv else mix(e)
