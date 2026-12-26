"""Make this episode's two pieces of music from scratch (no licence or credit needed).

sounds/music_info.wav  curious pluck loop for the facts        sounds/music_pop.wav  heavy rock-pop loop for the drop
"""
import sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, lfilter

HERE = Path(__file__).resolve().parent
SR = 48000
rng = np.random.default_rng(4)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
tm = lambda d: np.arange(int(SR * d)) / SR
filt = lambda x, c, k: sosfilt(butter(2, c, k, fs=SR, output="sos"), x)


class Loop:
    """Notes that ring past the end wrap to the start, so the loop has no seam."""
    def __init__(self, beats, bpm):
        self.b = 60 / bpm
        self.x = np.zeros((int(round(beats * self.b * SR)), 2))

    def add(self, y, beat, g=1.0, pan=0.0):
        i = (int(round(beat * self.b * SR)) + np.arange(len(y))) % len(self.x)
        np.add.at(self.x, i, np.stack([y * (1 - pan), y * (1 + pan)], 1) * g)


# ---------- instruments ----------
def pizz(m, d=0.55):
    t, f = tm(d), hz(m)
    y = sum(np.sin(2 * np.pi * f * k * t) / k**1.3 * np.exp(-t * (6 + 5 * k)) for k in range(1, 9))
    y[:480] += filt(rng.normal(0, 1, 480), [900, 4000], "band") * np.linspace(0.5, 0, 480)
    return y

def marimba(m, d=0.7):
    t, f = tm(d), hz(m)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22)

def upright(m, d=0.6):
    t, f = tm(d), hz(m)
    return sum(np.sin(2 * np.pi * f * k * t) / k**2 for k in range(1, 5)) * np.exp(-t * 5) * np.minimum(t / 0.006, 1)

def tick(p):
    t = tm(0.04)
    return np.sin(2 * np.pi * p * t) * np.exp(-t * 160)

def shaker(d=0.07):
    t = tm(d)
    return filt(rng.normal(0, 1, len(t)), 6500, "high") * np.sin(np.pi * t / d) ** 2

def kick():
    t = tm(0.32)
    return np.sin(2 * np.pi * np.cumsum(48 + 130 * np.exp(-t * 38)) / SR) * np.exp(-t * 9) + np.exp(-t * 500) * 0.4

def clap():
    t = tm(0.22)
    e = sum(np.where(t > o, np.exp(-(t - o) * 90), 0) for o in (0, 0.011, 0.022)) * 0.5 + np.exp(-t * 20) * 0.5
    return filt(rng.normal(0, 1, len(t)), [900, 6000], "band") * e

def hat(d=0.06):
    t = tm(d)
    return filt(rng.normal(0, 1, len(t)), 8000, "high") * np.exp(-t * 60)

def saws(m, d, spread=0.12, voices=7, cut=7000):
    t = tm(d)
    y = sum(2 * ((hz(m + s) * t + rng.random()) % 1) - 1 for s in np.linspace(-spread, spread, voices)) / voices
    return filt(y, cut, "low") * np.minimum(t / 0.004, 1) * np.minimum((d - t) / 0.02, 1)

def crash():
    t = tm(1.6)
    return filt(rng.normal(0, 1, len(t)), 4500, "high") * np.exp(-t * 3)


# ---------- the tracks ----------
def info():
    """8 bars, 104 bpm: tiptoeing plucks, a questioning marimba, clock ticks."""
    L = Loop(32, 104)
    chords = [(48, (60, 64, 67)), (45, (60, 64, 69)), (50, (62, 65, 69)), (43, (59, 62, 65))] * 2
    tune = [(0, 72), (0.5, 76), (1.5, 79), (2, 78), (3, 79), (4.5, 76), (5, 72), (6, 75), (6.5, 76),
            (8, 74), (8.5, 77), (9.5, 81), (10, 80), (11, 81), (12.5, 79), (13, 77), (14, 74), (14.5, 71)]
    for i, (root, ch) in enumerate(chords):
        b = i * 4
        L.add(upright(root), b, 0.8); L.add(upright(root + 7), b + 2, 0.6)
        for off in (1, 3):
            for k, n in enumerate(ch):
                L.add(pizz(n), b + off + k * 0.012, 0.3, (k - 1) * 0.35)
        L.add(pizz(ch[2] + 12), b + 3.5, 0.16, 0.4)
        for q in range(8):
            L.add(tick(2300 if q % 2 else 1700), b + q / 2, 0.16, -0.5)
            L.add(shaker(), b + q / 2 + 0.25, 0.05, 0.5)
    for rep in (0, 16):
        for t, n in tune:
            L.add(marimba(n), rep + t, 0.34, 0.15)
    for k, n in enumerate((67, 71, 74, 77)):              # little rise that asks a question
        L.add(marimba(n + 12), 30 + k * 0.5, 0.2, -0.2)
    return L.x

def string(m, d, bright=0.5, damp=0.996):
    """A plucked string (Karplus-Strong), tuned between samples."""
    per = SR / hz(m) - 0.5
    N, f = int(per), per - int(per)
    x = np.zeros(int(SR * d))
    x[: N] = filt(rng.uniform(-1, 1, N), 2500 + 6000 * bright, "low")
    fb = np.zeros(N + 3); fb[0] = 1
    fb[N : N + 3] = -damp * np.convolve([1 - f, f], [0.5, 0.5])
    return lfilter([1], fb, x)

def amp(x, drive):
    """Overdrive, then a speaker cabinet."""
    x = filt(x, 90, "high")
    x = np.tanh(x * drive + 0.12) - np.tanh(0.12)
    x = np.tanh(filt(x, 5200, "low") * 1.8)
    return filt(x, 4300, "low") + 0.5 * filt(x, [90, 220], "band")

def power(root, d, mute=False):
    """One distorted power chord: root, fifth, octave."""
    dm = 0.955 if mute else 0.9985
    y = sum(string(root + k + det, d, 0.25 if mute else 0.6, dm) * g for k, g in ((0, 1), (7, 0.8), (12, 0.6)) for det in (rng.uniform(-0.05, 0.05),))
    y = amp(y, 9)
    n = len(y); r = int(0.012 * SR)
    y[-r:] *= np.linspace(1, 0, r)
    return y

def rock_kick():
    t = tm(0.28)
    return np.tanh(2.2 * (np.sin(2 * np.pi * np.cumsum(52 + 190 * np.exp(-t * 55)) / SR) * np.exp(-t * 11) + 0.5 * np.exp(-t * 350)))

def snare(d=0.28):
    t = tm(d)
    body = np.sin(2 * np.pi * np.cumsum(185 + 90 * np.exp(-t * 60)) / SR) * np.exp(-t * 20)
    return np.tanh(1.9 * (body + 0.9 * filt(rng.normal(0, 1, len(t)), [1200, 9000], "band") * np.exp(-t * 17)))

def pop():
    """150 bpm rock-pop. The first 5 beats (2 s) are the shout (one huge ringing chord), the next 4 are the cash burst
    (sixteenth-note chugs, 0.1 s apart, the same pulse as CHING). The second half repeats with a higher ending."""
    D, G = Loop(18, 150), Loop(18, 150)
    b = D.b
    for o, (r1, r2, r3) in ((0, (40, 43, 45)), (9, (40, 43, 47))):
        # shout bar: hit, ring, two stabs
        for pan in (-0.85, 0.85):                          # played twice, left and right, for width
            G.add(power(r1, 3.4 * b), o, 0.62, pan)
            G.add(power(r2, 0.7 * b), o + 3.5, 0.6, pan); G.add(power(r3, 0.75 * b), o + 4.25, 0.62, pan)
            # burst bar: chugs with accents
            for q in range(16):
                acc = q in (0, 6, 12)
                n = {0: r1, 6: r2, 12: r3}.get(q, r1)
                G.add(power(n, 0.5 * b if acc else 0.24 * b, not acc), o + 5 + q / 4, 0.62 if acc else 0.5, pan)
        for t, n, d in ((0, r1, 3.4), (3.5, r2, .7), (4.25, r3, .75), *[(5 + q / 2, r1, .48) for q in range(8)]):
            G.add(np.tanh(2 * saws(n - 12, d * b, 0.03, 3, 1100)), o + t, 0.5)
        # singable lead on top, so it stays pop
        for t, n, d in ((0, 76, .7), (.75, 79, .7), (1.5, 83, 2), (3.5, 81, .7), (4.25, 79, .7),
                        (5, 83, .45), (5.5, 83, .45), (6, 86, .7), (6.75, 83, .45), (7.25, 81, .45), (7.75, 79, .45), (8.25, 81 if o == 0 else 88, .7)):
            G.add(amp(string(n, d * b, 0.8, 0.999) + string(n + 0.08, d * b, 0.8, 0.999), 6) * np.minimum((d * b - tm(d * b)) / 0.01, 1), o + t, 0.30, 0.1)
        for t in (0, .75, 1.5, 2.5, 3.5, 4.25, *[5 + q / 4 for q in (0, 1, 2, 4, 6, 7, 8, 10, 12, 13, 14)]):
            D.add(rock_kick(), o + t, 1.0)
        for t in (1, 3, 6, 8):
            D.add(snare(), o + t, 0.95)
        for k, t in enumerate((8.25, 8.5, 8.75)):
            D.add(snare(0.16), o + t, 0.6 + 0.12 * k, -0.2)
        for t in (0, 3.5, 5):
            D.add(crash(), o + t, 0.42, 0.3 if t else -0.3)
        for q in range(18):
            D.add(hat(0.1), o + q / 2, 0.28, 0.4)
    e = np.abs(D.x).max(1)                                  # guitars step back for a moment on every drum hit
    e = np.convolve(e, np.ones(1440) / 1440, "same"); e = np.minimum(e / 0.35, 1)
    g = G.x / np.sqrt(np.mean(G.x**2)) * 0.17 * (1 - 0.5 * e)[:, None]
    return np.tanh((D.x * 0.75 + g) * 1.1)


def shutter():
    """Camera shutter: two crisp clacks (mirror up, mirror down) and a tiny motor whirr."""
    t = tm(0.2)
    y = np.zeros(len(t))
    for at, g, lo in ((0, 1, 1500), (0.065, 0.8, 1100)):
        u = np.clip(t - at, 0, None)
        on = (t >= at)
        y += on * g * (filt(rng.normal(0, 1, len(t)), [lo, 11000], "band") * np.exp(-u * 170) + 0.5 * np.sin(2 * np.pi * 2100 * u) * np.exp(-u * 220))
    y += 0.05 * filt(rng.normal(0, 1, len(t)), [2500, 5000], "band") * (t > 0.075) * np.exp(-np.clip(t - 0.075, 0, None) * 25)
    return y / np.abs(y).max()


# ---------- stand-in effects, until the maker picks real ones ----------
def lick():
    t = tm(0.34)
    f = 500 + 1500 * (t / 0.34) ** 1.5
    n = filt(rng.normal(0, 1, len(t)), [500, 5000], "band") * (1 + 0.6 * np.sin(2 * np.pi * 38 * t))
    y = (0.5 * n + 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / 0.34) ** 1.5
    k = tm(0.03); y[-len(k):] += np.sin(2 * np.pi * 1400 * k) * np.exp(-k * 160) * 0.8
    return y

def gulp():
    t = tm(0.2)
    f = 190 + 260 * np.exp(-((t - 0.05) / 0.03) ** 2) + 330 * np.clip((t - 0.09) / 0.1, 0, 1) ** 2
    return np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (np.exp(-((t - 0.04) / 0.035) ** 2) + 0.9 * np.exp(-((t - 0.14) / 0.03) ** 2))

def ching():
    """Cash register: a mechanical clack, then two bright bells."""
    t = tm(0.5)
    bell = sum(a * np.sin(2 * np.pi * p * t) * np.exp(-t * d) for p, a, d in ((2093, 1, 9), (2637, 0.8, 10), (4186, 0.5, 15), (5588, 0.35, 20)))
    return bell * 0.5 + filt(rng.normal(0, 1, len(t)), [1500, 9000], "band") * np.exp(-t * 90) * 0.9

def bass_hit():
    t = tm(1.1)
    sub = np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(38 + 120 * np.exp(-t * 22)) / SR)) * np.exp(-t * 3.6)
    return sub + 0.6 * filt(rng.normal(0, 1, len(t)), [80, 2500], "band") * np.exp(-t * 16)

def thud():
    t = tm(0.4)
    return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(60 + 90 * np.exp(-t * 40)) / SR)) * np.exp(-t * 13) + 0.4 * filt(rng.normal(0, 1, len(t)), 700, "low") * np.exp(-t * 25)


# frames of every flash: shot start in seconds, then frames inside the shot
FLASHES = [15 + f / 30 for f in (4, 8, 12, 16)] + [15.6 + f / 30 for f in (1, 16, 32)] + [17.2 + f / 30 for f in (1, 14, 27)]

def level(x, db):
    y = x / np.sqrt(np.mean(x**2)) * 10 ** (db / 20)
    pk = np.abs(y).max()
    return y if pk <= 0.97 else np.tanh(y / 0.97) * 0.97

if __name__ == "__main__":
    (HERE / "sounds").mkdir(exist_ok=True)
    a, p = level(info(), -24), level(pop(), -10)
    sf.write(HERE / "sounds/music_info.wav", a, SR, subtype="PCM_16")
    sf.write(HERE / "sounds/music_pop.wav", p, SR, subtype="PCM_16")
    # preview on the script's timing: facts 0-15 s, dip, drop at 15.6 s, dead stop at 18.5 s
    n = lambda s: int(s * SR)
    out = np.zeros((n(19.5), 2))
    out[: n(15)] = np.resize(a, (n(15), 2)); out[n(15) - 2400 : n(15)] *= np.linspace(1, 0, 2400)[:, None]
    out[: n(0.05)] *= np.linspace(0, 1, n(0.05))[:, None]
    out[n(15.6) : n(18.5)] = p[: n(2.9)]; out[n(18.5) - 240 : n(18.5)] *= np.linspace(1, 0, 240)[:, None]
    for f in (lick, gulp, ching, bass_hit, thud):
        y = f()
        sf.write(HERE / f"sounds/{f.__name__}.wav", y / np.abs(y).max() * 0.8, SR, subtype="PCM_16")
    click = shutter()
    sf.write(HERE / "sounds/shutter.wav", click * 0.8, SR, subtype="PCM_16")
    for k, t in enumerate(FLASHES):                         # louder over the rock than in the silence
        pan, g, i = (-0.4, 0.4, 0)[k % 3], 0.35 if t < 15.6 else 0.75, n(t)
        out[i : i + len(click)] += np.stack([click * (1 - pan), click * (1 + pan)], 1) * g
    out[n(18.5):] = 0
    print("peak before limiter", round(np.abs(out).max(), 2))
    out = np.where(np.abs(out) > 0.8, np.sign(out) * (0.8 + 0.18 * np.tanh((np.abs(out) - 0.8) / 0.18)), out)
    (HERE / "build").mkdir(exist_ok=True)
    sf.write(HERE / "build/music_preview.wav", out, SR, subtype="PCM_16")
    for nme, y in (("info", a), ("pop", p)):
        print(nme, round(len(y) / SR, 2), "s  rms", round(20 * np.log10(np.sqrt(np.mean(y**2))), 1), "peak", round(np.abs(y).max(), 2),
              "seam jump", round(np.abs(y[0] - y[-1]).max(), 3))
