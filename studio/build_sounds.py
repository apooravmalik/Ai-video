"""Rebuild library/sounds/*.wav. Every sound is generated here from scratch, so nothing needs a licence."""

import numpy as np, soundfile as sf
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "library/sounds"
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(1)


def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)


def lp(x, c):
    return sosfilt(butter(2, c, "low", fs=SR, output="sos"), x)


def tm(d):
    return np.arange(int(SR * d)) / SR


def osc(fr):
    return np.sin(2 * np.pi * np.cumsum(fr) / SR)


def noise(d):
    return rng.normal(0, 1, int(SR * d))


def whoosh(d=0.35, hi=3000):
    t = tm(d)
    x = noise(d)
    a = np.sin(np.pi * t / d) ** 2
    return (bp(x, 300, 900) * (1 - t / d) + bp(x, 900, hi) * (t / d)) * a * 0.7


def pop(p=500):
    t = tm(0.09)
    return osc(p * (1 + 2.5 * t / 0.09)) * np.exp(-t * 35)


def ding(p=1320, d=0.9):
    t = tm(d)
    return sum(a * np.sin(2 * np.pi * p * m * t) * np.exp(-t * k) for m, a, k in ((1, 0.6, 5), (2.01, 0.3, 8), (3.02, 0.15, 13)))


def boing(d=0.8, p=190):
    t = tm(d)
    return osc(p * (1 + 0.55 * np.sin(2 * np.pi * (13 - 7 * t / d) * t) * np.exp(-t * 3) + 0.6 * np.exp(-t * 9))) * np.exp(
        -t * 4
    ) * 0.9 + 0.25 * osc(2 * p * (1 + 0.5 * np.sin(2 * np.pi * 11 * t) * np.exp(-t * 3))) * np.exp(-t * 5)


def flap():
    t = tm(0.07)
    return bp(noise(0.07), 180, 1400) * np.sin(np.pi * t / 0.07) ** 2


def horn(d=0.3):
    t = tm(d)
    x = np.sign(osc(np.full(len(t), 415.0))) * 0.4 + np.sign(osc(np.full(len(t), 523.0))) * 0.4
    return lp(x, 2200) * np.minimum(1, np.minimum(t / 0.01, (d - t) / 0.03)) * 0.5


def crash():
    d = 1.1
    t = tm(d)
    x = noise(d)
    m = sum(np.sin(2 * np.pi * q * t + q) * np.exp(-t * k) for q, k in ((311, 7), (473, 6), (742, 9), (1190, 10), (1873, 14)))
    return lp(x, 2500) * np.exp(-t * 11) + 0.35 * m + 1.1 * osc(95 * np.exp(-t * 9) + 42) * np.exp(-t * 7)


def plop():
    t = tm(0.16)
    return osc(900 * np.exp(-t * 16) + 160) * np.exp(-t * 20) + 0.4 * lp(noise(0.16), 900) * np.exp(-t * 30)


def snap():
    t = tm(0.18)
    return bp(noise(0.18), 1200, 6000) * np.exp(-t * 70) * 1.1 + osc(300 * (1 + np.exp(-t * 30))) * np.exp(-t * 24) * 0.6


def coo(d=0.5):
    t = tm(d)
    return osc(330 + 70 * np.sin(2 * np.pi * t / d * 1.0) + 18 * np.sin(2 * np.pi * 26 * t)) * np.sin(np.pi * t / d) * 0.5


def clank():
    t = tm(0.5)
    return sum(np.sin(2 * np.pi * q * t) * np.exp(-t * k) for q, k in ((820, 10), (1370, 12), (2210, 16), (3480, 22))) * 0.35


def tick():
    t = tm(0.02)
    return bp(noise(0.02), 1500, 5000) * np.exp(-t * 220)


def scratch():
    t = tm(0.45)
    return bp(noise(0.45), 500, 3500) * np.abs(np.sin(2 * np.pi * (3 + 4 * t) * t * 1.6)) * np.exp(-t * 3) + 0.35 * osc(
        600 + 500 * np.sin(2 * np.pi * 5 * t)
    ) * np.exp(-t * 5)


def scream(d=1.0):
    t = tm(d)
    w = osc(700 * np.exp(-t * 0.9) + 30 * np.sin(2 * np.pi * 9 * t))
    return (np.tanh(3 * w) * 0.5) * np.exp(-t * 2.3)


def whistle():
    t = tm(0.55)
    return osc(1900 - 1500 * (t / 0.55) ** 1.3) * np.minimum(1, t / 0.05) * 0.35


def rumble():
    d = 3.0
    t = tm(d)
    return lp(noise(d), 140) * np.sin(np.pi * t / d) ** 0.7 * 3.2


def wind():
    d = 6.0
    t = tm(d)
    return (
        bp(noise(d), 250, 700)
        * (0.6 + 0.4 * np.sin(2 * np.pi * 0.45 * t))
        * np.minimum(1, np.minimum(t / 0.2, (d - t) / 0.4))
        * 0.45
    )


def sad():
    t = tm(0.7)
    return osc(np.where(t < 0.3, 494.0, 392.0)) * np.exp(-(t % 0.3) * 5) * 0.5


def gutar_gu(d=1.33):
    """Guttu's proud coo: two short notes, then a long rolling one."""
    t = tm(d)
    u = t / d
    env = np.clip(
        np.interp(u, [0, 0.04, 0.13, 0.17, 0.21, 0.32, 0.38, 0.44, 0.85, 1], [0, 1, 0.8, 0.1, 0.9, 0.7, 0.1, 1, 0.9, 0]), 0, 1
    )
    p = 300 + 90 * np.sin(np.pi * np.clip(u * 1.6, 0, 1)) + 70 * u * (u > 0.45)
    roll = 0.55 + 0.45 * np.sin(2 * np.pi * 23 * t + 1.2 * np.sin(2 * np.pi * 3 * t))
    ph = 2 * np.pi * np.cumsum(p * (1 + 0.025 * np.sin(2 * np.pi * 23 * t))) / SR
    y = lp(
        (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph) + 0.12 * bp(noise(d), 250, 900)) * env * (0.35 + 0.65 * roll),
        1900,
    )
    return y / np.abs(y).max() * 0.8


def traffic(d=3.4):
    """Street noise: engine hum, tyre hiss and two far-off horns."""
    t = tm(d)
    x = lp(noise(d), 400) * 1.6 + bp(noise(d), 600, 2000) * 0.12
    x = x * (0.75 + 0.25 * np.sin(2 * np.pi * 0.7 * t)) + 0.12 * np.sign(osc(62 + 6 * np.sin(2 * np.pi * 0.4 * t))) * 0.5
    for at, g in ((0.8, 0.25), (2.3, 0.18)):
        h = horn(0.18) * g
        i = int(at * SR)
        x[i : i + len(h)] += h
    return x * np.minimum(1, t / 0.15) * 0.45


def sip():
    d = 0.6
    t = tm(d)
    am = 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(28 + 30 * t / d) / SR)
    return bp(noise(d), 900 , 4200) * am * np.sin(np.pi * np.minimum(1, t / d)) ** 0.6 * 0.6


def beep():
    t = tm(0.34)
    on = ((t < 0.11) | ((t > 0.19) & (t < 0.31))).astype(float)
    return np.sin(2 * np.pi * 1760 * t) * lp(on, 400) * 0.45


def screech():
    d = 0.9
    t = tm(d)
    f = 1500 - 500 * t / d + 60 * np.sin(2 * np.pi * 37 * t)
    y = np.tanh(2.5 * (osc(f) + 0.6 * osc(f * 1.51))) * 0.3 + bp(noise(d), 2000, 6000) * 0.25
    return y * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.25)


def boom():
    """Sonic boom: two sharp thumps and a low tail."""
    d = 1.4
    t = tm(d)
    y = lp(noise(d), 180) * np.exp(-t * 3.5) * 3
    for at in (0.0, 0.13):
        u = np.maximum(0, t - at)
        y += (t >= at) * (osc(55 + 90 * np.exp(-u * 20)) * np.exp(-u * 8) * 1.2 + noise(d) * np.exp(-u * 140) * 0.35)
    return y


def engine():
    """Auto engine cranking, then catching."""
    d = 1.3
    t = tm(d)
    rate = np.where(t < 0.55, 9.0, 24 + 10 * np.clip((t - 0.55) / 0.4, 0, 1))
    ph = np.cumsum(rate) / SR % 1
    pulse = np.exp(-ph * 7)
    y = (osc(70 + rate) + 0.8 * lp(noise(d), 700) * 2) * pulse
    return y * np.where(t < 0.55, 0.55, 1.0) * np.minimum(1, (d - t) / 0.3) * 0.7


def puff():
    t = tm(0.28)
    return lp(noise(0.28), 1100) * np.minimum(1, t / 0.02) * np.exp(-t * 16) * 1.1


def na():
    t = tm(0.22)
    return (
        sum(np.sin(2 * np.pi * q * t) * np.exp(-t * k) for q, k in ((370, 16), (742, 20), (1115, 28))) * 0.5
        + bp(noise(0.22), 2000, 6000) * np.exp(-t * 160) * 0.6
    )


def ge():
    t = tm(0.4)
    return osc(78 + 45 * np.exp(-t * 12) + 18 * np.sin(np.pi * t / 0.4)) * np.exp(-t * 7)


def pl(p):
    t = tm(0.35)
    return (np.sin(2 * np.pi * p * t) + 0.4 * np.sin(4 * np.pi * p * t) + 0.2 * np.sin(6 * np.pi * p * t)) * np.exp(-t * 11)


def ba(p):
    t = tm(0.3)
    return np.tanh(1.6 * np.sin(2 * np.pi * p * t)) * np.exp(-t * 6)


hz = lambda m: 440 * 2 ** ((m - 69) / 12)
mel = [62, None, 65, 67, None, 69, 67, 65, 62, None, 60, 62, None, 65, 62, None]


def music():
    """16-second loop at 120 bpm: tabla, bass and pluck."""
    n = SR * 16
    x = np.zeros(n)

    def add(y, t, g):
        i = int(t * SR)
        idx = (i + np.arange(len(y))) % n
        x[idx] += y * g

    for i in range(64):
        t = i * 0.25
        if i % 8 in (0, 3, 6):
            add(ge(), t, 0.8)
        else:
            add(na(), t, 0.28 if i % 2 else 0.42)
        if i % 4 == 0:
            add(ba(hz([38, 38, 36, 41][i // 16])), t, 0.55)
        if mel[i % 16]:
            add(pl(hz(mel[i % 16] + 12)), t, 0.22)
    return x / np.sqrt(np.mean(x**2)) * 0.1


def gulp(d=0.3):
    """A big cartoon swallow: the throat closes, then opens lower down."""
    t = tm(d)
    f = np.interp(t, [0, 0.07, 0.13, 0.2, d], [210, 95, 80, 230, 150])
    a = np.interp(t, [0, 0.015, 0.08, 0.12, 0.15, 0.2, d], [0, 1, 0.5, 0.08, 1, 0.7, 0])
    return (osc(f) + 0.45 * osc(2 * f) + 0.2 * osc(3 * f)) * a + bp(noise(d), 300, 1100) * a * 0.12


def rev(points=((0, 48), (0.28, 120), (0.42, 78), (0.75, 175), (1.0, 120)), d=1.0):
    """An engine revving: a rough pulse train with a growl under it. points are (second, pitch)."""
    t = tm(d)
    f = np.interp(t, *zip(*points)) * (1 + 0.012 * lp(noise(d), 30) / 0.05)
    x = sum(np.sin(2 * np.pi * np.cumsum(f * m) / SR + m) / m**0.75 for m in (0.5, 1, 1.5, 2, 3, 4, 5, 6, 8))
    x = np.tanh(x * 1.6) + bp(noise(d), 200, 1800) * 0.25 * (0.4 + f / f.max())
    return lp(x, 3200) * np.interp(t, [0, 0.03, d - 0.12, d], [0, 1, 1, 0]) * np.interp(f, [40, 175], [0.55, 1])


def splash(d=1.5):
    """Something heavy hits the water: slap, body of spray, then drops falling back."""
    t = tm(d)
    x = bp(noise(d), 500, 7000) * np.exp(-t * 5) * np.interp(t, [0, 0.01], [0, 1]) + lp(noise(d), 260) * 3 * np.exp(-t * 9)
    x += bp(noise(d), 1500, 9000) * 0.5 * np.exp(-((t - 0.38) ** 2) / 0.03)
    for _ in range(26):
        i, k = int(rng.uniform(0.35, d - 0.12) * SR), tm(0.07)
        x[i : i + len(k)] += osc(rng.uniform(700, 1700) * (1 + 6 * k)) * np.exp(-k * 60) * rng.uniform(0.1, 0.35)
    return x * np.interp(t, [d - 0.2, d], [1, 0])


def skid(d=1.7):
    """Tyres sliding sideways: several squeals that wobble against each other, over rubber noise."""
    t = tm(d)
    x = np.zeros(len(t))
    for f0, g in ((1040, 1), (1270, 0.7), (1590, 0.55), (2130, 0.3)):
        w = lp(noise(d), 14)
        w = w / np.abs(w).max()
        x += g * osc(f0 * (1 + 0.07 * w + 0.05 * np.sin(2 * np.pi * 2.3 * t + f0) - 0.12 * t / d))
    x = np.tanh(1.6 * x) * 0.5 + bp(noise(d), 900, 5200) * 0.35
    flutter = 0.8 + 0.2 * np.sign(np.sin(2 * np.pi * 31 * t))
    return lp(x * flutter, 6500) * np.interp(t, [0, 0.03, d - 0.3, d], [0, 1, 0.9, 0])


def rock(bars=8, bpm=156, tune=0, drive=14, double=False):
    """A heavy rock riff: two distorted guitars, bass and drums. Starts on a crash and loops.

    tune: semitones lower. drive: distortion. double: double-kick drums and a crash every bar, for the loudest moments."""
    beat = 60 / bpm
    n = int(SR * beat * 4 * bars)
    out = np.zeros(n)

    def add(y, t, g, bus=None):
        bus = out if bus is None else bus
        i = int(t * SR)
        y = y[: max(0, n - i)]
        bus[i : i + len(y)] += y * g

    def string(f, d, mute, seed):
        """One plucked string (Karplus-Strong)."""
        k = int(SR / f)
        r = np.random.default_rng(seed)
        buf, m = lp(r.uniform(-1, 1, k), 5000), int(SR * d)
        y, keep = np.empty(m), 0.965 if mute else 0.9975
        for a in range(0, m, k):
            y[a : a + k] = buf[: min(k, m - a)]
            buf = keep * 0.5 * (buf + np.roll(buf, 1))
        return y * np.interp(np.arange(m) / SR, [0, d - 0.02, d], [1, 1, 0])

    def chord(root, d, mute, seed):
        return sum(string(hz(root + i) * (1 + 0.0015 * (seed % 3)), d, mute, seed + i) for i in (0, 7, 12))

    # each bar: (start in eighths, length in eighths, note above E, palm muted)
    a = [(0, 1.5, 0, 0), (1.5, 0.5, 0, 1), (2, 0.5, 0, 1), (2.5, 0.5, 0, 1), (3, 1, 3, 0), (4, 0.5, 0, 1), (4.5, 0.5, 0, 1), (5, 1, 5, 0), (6, 0.5, 0, 1), (6.5, 0.5, 0, 1), (7, 1, 3, 0)]
    b = [(0, 1.5, 0, 0), (1.5, 0.5, 0, 1), (2, 0.5, 0, 1), (2.5, 0.5, 0, 1), (3, 1, 3, 0), (4, 1, 5, 0), (5, 1, 6, 0), (6, 1, 5, 0), (7, 1, 3, 0)]
    for side in (0, 1):
        g = np.zeros(n)
        for bar in range(bars):
            for t, d, note, mute in (b if bar % 2 else a):
                add(chord(40 - tune + note, d * beat / 2 * 0.97, mute, 10 * bar + int(t * 2) + 500 * side), (bar * 4 + t / 2) * beat + 0.007 * side, 1.0, g)
        g = np.tanh(drive * bp(g, 110 if not tune else 75, 3800))
        out += lp(bp(g, 90, 4200), 4300) * 0.42
    bass = np.zeros(n)
    for bar in range(bars):
        for t, d, note, mute in (b if bar % 2 else a):
            q = tm(d * beat / 2 * 0.95)
            f = hz(28 - tune + note)
            add((np.sin(2 * np.pi * f * q) + 0.5 * np.sin(4 * np.pi * f * q) + 0.25 * np.sin(6 * np.pi * f * q)) * np.exp(-q * 2), (bar * 4 + t / 2) * beat, 1, bass)
    out += np.tanh(bass * 1.5) * 0.4
    q = tm(0.22)
    kick = osc(48 + 130 * np.exp(-q * 38)) * np.exp(-q * 14) + bp(noise(0.22), 2000, 5000) * np.exp(-q * 160) * 0.5
    q = tm(0.2)
    snare = (osc(185 + 60 * np.exp(-q * 60)) * 0.7 + bp(noise(0.2), 1200, 8000) * 0.8) * np.exp(-q * 19)
    q = tm(0.05)
    hat = bp(noise(0.05), 7000, 14000) * np.exp(-q * 70)
    q = tm(1.6)
    cym = bp(noise(1.6), 3500, 13000) * np.exp(-q * 2.6)
    for bar in range(bars):
        for e in range(8):
            t = (bar * 4 + e / 2) * beat
            add(hat, t, 0.5 if e % 2 else 0.8)
            if e in (0, 3, 4, 7) if bar % 2 else e in (0, 3, 5):
                add(kick, t, 1.25)
            if double:
                add(kick, t, 0.7)
                add(kick, t + beat / 4, 0.85)
            if e in (2, 6):
                add(snare, t, 1.05 if not double else 1.5)
        if bar % 4 == 0 or double:
            add(cym, bar * 4 * beat, 0.75)
    x = np.tanh(out * 0.9)
    return x / np.sqrt(np.mean(x**2)) * 0.2


def swell(t, d, a=0.01, b=0.05):
    return np.minimum(1, np.minimum(t / a, (d - t) / b))


def wet_blink():
    d = 0.24
    t = tm(d)
    y = np.zeros(len(t))
    for at, p in ((0.0, 520), (0.12, 760)):  # lid shuts, lid peels open
        u = np.maximum(0, t - at)
        y += (t >= at) * (osc(p * (1 + 1.3 * u / 0.09)) * np.exp(-u * 42) * 0.7 + bp(noise(d), 900, 3800) * np.exp(-u * 55) * 0.5)
    return y


def hat_flop():
    t = tm(0.3)
    return lp(noise(0.3), 700) * np.exp(-t * 22) * 2.2 + osc(150 * np.exp(-t * 10) + 60) * np.exp(-t * 16) * 0.7


def squish():
    d = 0.38
    t = tm(d)
    w = np.sin(2 * np.pi * (9 + 16 * t / d) * t) ** 2
    return (bp(noise(d), 350, 2400) * w * 1.1 + 0.5 * osc(240 + 380 * t / d + 60 * np.sin(2 * np.pi * 24 * t)) * w) * swell(t, d, 0.02, 0.12)


def eep():
    d = 0.24
    t = tm(d)
    f = 1250 + 950 * (t / d) ** 0.6 + 35 * np.sin(2 * np.pi * 28 * t)
    return (osc(f) * 0.6 + osc(2 * f) * 0.16) * swell(t, d, 0.012, 0.06)


def lion_gulp():
    d = 0.34
    t = tm(d)
    u = np.maximum(0, t - 0.13)
    return osc(260 * np.exp(-t * 5) + 70) * np.exp(-t * 15) + (t >= 0.13) * osc(130 + 1500 * u) * np.exp(-u * 24) * 0.9


def camera_click():
    t = tm(0.2)
    u = np.maximum(0, t - 0.075)
    return bp(noise(0.2), 1800, 7000) * (np.exp(-t * 160) + 0.7 * (t >= 0.075) * np.exp(-u * 130)) + 0.2 * osc(np.full(len(t), 2400.0)) * np.exp(-t * 90)


def sand_trickle():
    d = 2.0
    t = tm(d)
    grain = np.abs(lp(rng.normal(0, 1, len(t)), 60))
    return bp(noise(d), 2600, 9000) * (0.35 + 5 * grain) * swell(t, d, 0.1, 0.9) * 0.7


def growl():
    d = 1.5
    t = tm(d)
    f = 62 + 16 * np.sin(np.pi * t / d) + 3 * np.sin(2 * np.pi * 7 * t)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    rough = 0.55 + 0.45 * np.sin(2 * np.pi * 24 * t + 2 * np.sin(2 * np.pi * 3 * t))
    x = saw * 0.9 + lp(noise(d), 500) * 1.3
    return (bp(x, 90, 420) + 0.6 * bp(x, 500, 1100)) * rough * swell(t, d, 0.18, 0.45) * 1.6


SOUNDS = dict(
    wet_blink=wet_blink,
    hat_flop=hat_flop,
    squish=squish,
    eep=eep,
    lion_gulp=lion_gulp,
    camera_click=camera_click,
    sand_trickle=sand_trickle,
    growl=growl,
    whoosh_short=lambda: whoosh(0.25),
    whoosh=lambda: whoosh(0.4),
    whoosh_big=lambda: whoosh(0.9, 4500),
    pop=pop,
    ding=ding,
    boing=boing,
    crash=crash,
    plop=plop,
    snap=snap,
    coo=coo,
    gutar_gu=gutar_gu,
    clank=clank,
    tick=tick,
    scratch=scratch,
    scream=scream,
    horn_short=lambda: horn(0.16),
    horn=lambda: horn(0.45),
    whistle=whistle,
    rumble=rumble,
    wind=wind,
    sad=sad,
    music_loop=music,
    traffic=traffic,
    sip=sip,
    beep=beep,
    screech=screech,
    boom=boom,
    engine=engine,
    puff=puff,
    gulp=gulp,
    rev=rev,
    rev_off=lambda: rev(((0, 90), (0.2, 190), (0.3, 130), (0.75, 230), (1.3, 260)), 1.3),
    splash=splash,
    skid=skid,
    skid_short=lambda: skid(0.6),
    rock=rock,
    rock_heavy=lambda: rock(8, 178, 4, 30, True),
)
if __name__ == "__main__":
    import sys

    OUT.mkdir(exist_ok=True)
    only = sys.argv[1:]  # names, or everything
    for i in range(0 if only else 6):
        sf.write(OUT / f"flap_{i+1}.wav", flap() * 0.5, SR, subtype="PCM_16")
    for n, f in SOUNDS.items():
        if only and n not in only:
            continue
        y = f()
        pk = np.abs(y).max()
        sf.write(OUT / f"{n}.wav", y * 0.5 if pk <= 2 else y / pk, SR, subtype="PCM_16")
        print(n, round(len(y) / SR, 2), "peak", round(float(pk), 2))
