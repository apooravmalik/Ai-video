"""Stand-in sound effects for Slowmato and Kauwa-li, plus Kauwa-li's original qawwali-style beat.
Made from scratch (no licence needed), except the approved CC0/CC BY files copied from library/sfx.
Used until the maker picks real ones. Usage: python studio/make_stand_ins_2.py"""
from pathlib import Path
import subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt

ROOT = Path(__file__).resolve().parent.parent
SR, rng = 48000, np.random.default_rng(9)
S, K = "ep09_slowmato", "ep10_kauwali"
tm = lambda d: np.arange(int(SR * d)) / SR
noise = lambda d: rng.normal(0, 1, int(SR * d))


def filt(x, c, k="band", o=2):
    return sosfilt(butter(o, c, k, fs=SR, output="sos"), x)


def save(ep, name, y, peak=0.8, fade=200):
    y = y / np.abs(y).max() * peak
    y[:fade] *= np.linspace(0, 1, fade)
    y[-fade:] *= np.linspace(1, 0, fade)
    out = ROOT / "episodes" / ep / "sounds"
    out.mkdir(exist_ok=True)
    sf.write(out / f"{name}.wav", y, SR, subtype="PCM_16")


def put(bus, y, t, g=1.0):
    i = int(t * SR)
    y = y[: max(0, len(bus) - i)]
    bus[i : i + len(y)] += y * g


def approved(ep, name, stem, start=0, length=None):
    src = next((ROOT / "library/sfx").glob(stem + "_*.mp3"))
    out = ROOT / "episodes" / ep / "sounds"
    out.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", src, *(["-t", str(length), "-af", f"afade=out:st={length - 0.15}:d=0.15"] if length else []), "-ar", str(SR), "-ac", "1", out / f"{name}.wav"], check=True)


for job in (
    (S, "stomach", "growl_stomach", 0.3, 1.9), (S, "stamp", "stamp_thud"), (S, "ding_real", "bell_ding"),
    (K, "stamp", "stamp_thud"), (K, "crunch", "crunch"), (K, "record_scratch", "record_scratch"), (K, "phone_ding", "bell_ding"),
):
    approved(*job)

# ---------- Slowmato ----------
# a balloon let go: a raspy squeal that wobbles upwards
t = tm(1.3)
f = 330 + 420 * (t / 1.3) + 70 * np.sin(2 * np.pi * 13 * t) + 40 * np.sin(2 * np.pi * 31 * t)
buzz = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR))
save(S, "balloon", (filt(buzz, [400, 3800]) * 0.7 + filt(noise(1.3), [900, 6000]) * 0.35) * np.interp(t, [0, 0.04, 0.9, 1.3], [0, 1, 0.8, 0]), 0.75)
# one mechanical click, for the three fast cuts
t = tm(0.12)
save(S, "click", filt(noise(0.12), [1400, 7000]) * np.exp(-t * 90) + 0.8 * np.sin(2 * np.pi * 170 * t) * np.exp(-t * 60), 0.8)
# drumroll that swells
d = np.zeros(int(SR * 3.4))
for i, at in enumerate(np.arange(0, 3.35, 0.042)):
    q = tm(0.12)
    put(d, (np.sin(2 * np.pi * 190 * q) * np.exp(-q * 45) + filt(noise(0.12), [1200, 7000]) * np.exp(-q * 38) * 0.8), at + rng.uniform(-0.003, 0.003), 0.25 + 0.75 * at / 3.35)
save(S, "drumroll", d, 0.7)
# a tired little scooter: putt ... putt ... putt
d = np.zeros(int(SR * 2.6))
for at in (0.05, 0.42, 0.80, 1.22, 1.70, 2.22):
    q = tm(0.16)
    put(d, np.sin(2 * np.pi * (95 * q - 90 * q * q)) * np.exp(-q * 26) + filt(noise(0.16), [250, 1500]) * np.exp(-q * 34) * 0.7, at, rng.uniform(0.75, 1))
save(S, "putt", d, 0.6)
# one slow soft footstep
t = tm(0.4)
save(S, "footstep", np.sin(2 * np.pi * 70 * t) * np.exp(-t * 17) * 1.5 + filt(noise(0.4), [200, 1500]) * np.exp(-t * 26) * 0.6, 0.7)
# false teeth: two clacks and a rattle
d = np.zeros(int(SR * 0.7))
for at, g in ((0.0, 1), (0.16, 0.7), (0.27, 0.45), (0.34, 0.3), (0.39, 0.2)):
    q = tm(0.08)
    put(d, sum(np.sin(2 * np.pi * p * q) for p in (1750, 2630, 3480)) * np.exp(-q * 85) + filt(noise(0.08), [2000, 8000]) * np.exp(-q * 120), at, g)
save(S, "teeth", d, 0.7)
# Delhi jam: many horns at once, each with its own rhythm
d = np.zeros(int(SR * 3.2))
for f0, starts in ((392, (0, 0.55, 0.8, 1.7, 2.3)), (466, (0.12, 0.9, 1.3, 2.05)), (330, (0.3, 1.1, 2.5)), (554, (0.05, 0.25, 0.45, 1.5, 1.7, 2.7)), (622, (0.7, 1.95, 2.15))):
    for at in starts:
        L = rng.uniform(0.12, 0.42)
        q = tm(L)
        h = np.tanh(2.2 * (np.sin(2 * np.pi * f0 * q) + np.sin(2 * np.pi * f0 * 1.26 * q)))
        put(d, filt(h, [350, 3600]) * np.interp(q, [0, 0.012, L - 0.03, L], [0, 1, 1, 0]), at, rng.uniform(0.5, 1))
save(S, "jam", d + 0.05 * filt(noise(3.2), 300, "low"), 0.75)


# ---------- Kauwa-li ----------
def caw(L=0.42, f0=520, rough=1.0, seed=0):
    """One harsh crow call: a buzzy falling tone through a nasal throat."""
    r = np.random.default_rng(seed)
    t = tm(L)
    f = f0 * np.interp(t / L, [0, 0.12, 0.6, 1], [0.86, 1.12, 1.0, 0.78]) * (1 + 0.035 * rough * filt(r.normal(0, 1, len(t)), 90, "low") * 9)
    ph = np.cumsum(f) / SR
    x = 2 * (ph % 1) - 1 + 0.6 * np.sin(np.pi * ph * 2 * 0.5)
    x = x * (1 + 0.55 * rough * np.sin(2 * np.pi * 47 * t)) + r.normal(0, 0.5 * rough, len(t))
    y = filt(x, [900, 1900]) * 1.3 + filt(x, [2300, 3600]) * 0.8 + filt(x, [450, 800]) * 0.4
    return np.tanh(y * 1.8) * np.interp(t, [0, 0.025, L * 0.75, L], [0, 1, 0.8, 0])


save(K, "caw", caw(0.46, 510, 1, 1), 0.75)
save(K, "caw_annoyed", np.concatenate([caw(0.22, 600, 1.1, 2), np.zeros(1800), caw(0.30, 560, 1.1, 3)]), 0.75)
save(K, "caw_low", caw(0.85, 350, 1.2, 4), 0.75)
# the whole gang
d = np.zeros(int(SR * 2.6))
for i in range(34):
    put(d, caw(rng.uniform(0.2, 0.45), rng.uniform(430, 690), 1, 20 + i), 2.05 * (i / 34) ** 1.15 + rng.uniform(0, 0.08), rng.uniform(0.35, 1))
save(K, "caw_gang", d, 0.85)


def clap(seed=0):
    r = np.random.default_rng(seed)
    t = tm(0.22)
    y = np.zeros(len(t))
    for at in (0, 0.009, 0.019):  # several hands, never exactly together
        u = np.maximum(0, t - at)
        y += (t >= at) * r.normal(0, 1, len(t)) * np.exp(-u * 55)
    return filt(y, [900, 4200])


# "KAAW!" with a clap, one hit
d = np.zeros(int(SR * 0.6))
for i in range(9):
    put(d, caw(0.36, 440 + 32 * i, 1, 80 + i), rng.uniform(0, 0.02), 0.7)
put(d, clap(3), 0, 2.4)
save(K, "caw_clap", d, 0.9)
# tiffin clip
d = np.zeros(int(SR * 0.25))
q = tm(0.2)
put(d, sum(np.sin(2 * np.pi * p * q) * np.exp(-q * k) for p, k in ((1430, 40), (2870, 55), (4310, 70))) + filt(noise(0.2), [2000, 8000]) * np.exp(-q * 130), 0)
save(K, "tiffin", d, 0.6)
# net
t = tm(0.4)
save(K, "net", filt(noise(0.4), [500, 5000]) * np.sin(np.pi * (t / 0.4) ** 0.6) ** 2, 0.6)
# sweet morning birds
d = np.zeros(int(SR * 1.9))
for at in (0.02, 0.17, 0.30, 0.72, 0.82, 0.92, 1.02, 1.42, 1.58):
    L = rng.uniform(0.07, 0.12)
    q = tm(L)
    f = rng.uniform(3000, 4300) + rng.choice([-1, 1]) * 9000 * q
    put(d, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * q / L), at, rng.uniform(0.5, 1))
save(K, "birds", d, 0.45)

# ---------- the qawwali-style beat: original tune, 144 beats a minute, so 2 beats = 25 frames ----------
B = 60 / 144
BARS = 6  # of 4 beats: 10 seconds
out = np.zeros(int(SR * B * 4 * BARS))
hz = lambda n: 440 * 2 ** ((n - 69) / 12)


def reed(notes, d, seed=0):
    """Harmonium: two reeds a hair apart, bright, with the bellows breathing."""
    t = tm(d)
    x = np.zeros(len(t))
    for n in notes:
        for k, det in enumerate((1.0, 1.0035)):
            f = hz(n) * det
            x += sum(np.sin(2 * np.pi * f * h * t + h * (k + seed)) / h**0.85 for h in range(1, 11) if f * h < 9000)
    return filt(x, [180, 5200]) * np.interp(t, [0, 0.02, max(0.03, d - 0.05), d], [0, 1, 0.9, 0]) * (1 + 0.08 * np.sin(2 * np.pi * 5.2 * t))


def na(seed):  # sharp right-hand drum
    q = tm(0.16)
    r = np.random.default_rng(seed)
    return sum(a * np.sin(2 * np.pi * 420 * m * q) * np.exp(-q * k) for m, a, k in ((1, 1, 24), (2.01, 0.6, 32), (3.02, 0.35, 45))) + filt(r.normal(0, 1, len(q)), [2500, 9000]) * np.exp(-q * 160) * 0.7


def ge():  # deep left hand with the slide
    q = tm(0.34)
    f = 82 + 34 * np.exp(-((q - 0.1) ** 2) / 0.004)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-q * 9) * 1.6


# tune: (beat, length in beats, midi note), D minor with a flat second at the end of each phrase
A = [(0, 0.5, 74), (0.5, 0.5, 74), (1, 0.5, 77), (1.5, 0.5, 76), (2, 1, 74), (3, 0.5, 72), (3.5, 0.5, 74)]
C = [(0, 0.5, 77), (0.5, 0.5, 79), (1, 0.5, 81), (1.5, 0.5, 79), (2, 0.5, 77), (2.5, 0.5, 76), (3, 1, 75)]
D = [(0, 1, 81), (1, 0.5, 82), (1.5, 0.5, 81), (2, 0.5, 79), (2.5, 0.5, 77), (3, 1, 74)]
mel = np.zeros_like(out)
drone = np.zeros_like(out)
for bar in range(BARS):
    for b, L, n in (A, C, A, D, C, D)[bar]:
        put(mel, reed((n, n - 12), L * B * 0.96, bar), (bar * 4 + b) * B)
    put(drone, reed((50, 57, 62), 4 * B, 7), bar * 4 * B)
drum = np.zeros_like(out)
for bar in range(BARS):
    t0 = bar * 4 * B
    for b in (0, 0.75, 1.5, 2, 3.25):
        put(drum, ge(), t0 + b * B, 1.0 if b in (0, 2) else 0.6)
    for i, b in enumerate((0, 0.5, 1, 1.25, 1.5, 2.5, 3, 3.5, 3.75)):
        put(drum, na(bar * 10 + i), t0 + b * B, 0.75 if b == int(b) else 0.5)
    for b in (1, 3):  # everyone claps on 2 and 4
        put(drum, clap(bar * 4 + b), t0 + b * B, 1.3)
rms = lambda x: np.sqrt(np.mean(x**2))
out = drum / rms(drum) * 0.16 + mel / rms(mel) * 0.085 + drone / rms(drone) * 0.03
save(K, "qawwali", np.tanh(out * 1.3), 0.85, 60)
print("stand-in sounds written")
