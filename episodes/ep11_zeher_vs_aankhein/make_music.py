"""An original filmy love theme for this episode, in the spirit of old Hindi film romances: a harp run, sweeping strings, dholak and ghungroo,
a mandolin tremolo and a bansuri with slides. Everything is generated here: no sample, no existing song."""
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

SR, BPM = 48000, 92
B = 60 / BPM
rng = np.random.default_rng(11)
f = lambda m: 440 * 2 ** ((m - 69) / 12)
IN = 1.15  # the harp run and swell before the first beat
out = np.zeros((int(SR * (IN + B * 32 + 1.5)), 2))
T = lambda d: np.arange(int(SR * d)) / SR


def put(t, y, pan=0.0, g=1.0):
    i = int(t * SR)
    y = y[: max(0, len(out) - i)] * g
    out[i : i + len(y), 0] += y * np.sqrt((1 - pan) / 2)
    out[i : i + len(y), 1] += y * np.sqrt((1 + pan) / 2)


def pluck(m, d=1.4, bright=1.0):
    t = T(d)
    y = sum(a * np.sin(2 * np.pi * f(m) * k * (1 + 0.0003 * k * k) * t) * np.exp(-t * (2.6 + 1.6 * k)) for k, a in ((1, 1), (2, 0.6 * bright), (3, 0.4 * bright), (4, 0.25 * bright), (5, 0.15 * bright), (7, 0.07 * bright)))
    return y * np.minimum(1, t / 0.002)


def bansuri(notes):
    """notes: (start beat, midi, beats). One breath with slides (meend) between the notes and vibrato on the long ones."""
    a, z = notes[0][0], notes[-1][0] + notes[-1][2]
    t = T((z - a) * B)
    pitch, amp = np.zeros(len(t)), np.zeros(len(t))
    for s, m, d in notes:
        i, j = int((s - a) * B * SR), int((s - a + d) * B * SR)
        pitch[i:j] = m
        u = np.arange(j - i) / SR
        amp[i:j] = 0.82 + 0.18 * np.minimum(1, u / 0.15)
        pitch[i:j] += 0.16 * np.sin(2 * np.pi * 5.4 * u) * np.clip((u - 0.22) / 0.3, 0, 1)
    k = np.hanning(int(0.075 * SR))
    pad = len(k)
    pitch = np.convolve(np.pad(pitch, pad, "edge"), k / k.sum(), "same")[pad:-pad]
    p = 2 * np.pi * np.cumsum(f(pitch)) / SR
    air = sosfilt(butter(2, [1500, 6000], "band", fs=SR, output="sos"), rng.standard_normal(len(t))) * 0.09
    y = np.sin(p) + 0.28 * np.sin(2 * p) + 0.10 * np.sin(3 * p) + 0.03 * np.sin(4 * p) + air
    return y * amp * np.minimum(1, t / 0.07) * np.minimum(1, (t[-1] - t) / 0.14)


def strings(m, d, rise=0.35):
    t = T(d)
    vib = 0.0035 * np.sin(2 * np.pi * 5.6 * t + m)
    y = np.zeros(len(t))
    for e in (-0.004, -0.0015, 0.0017, 0.0042):
        p = 2 * np.pi * np.cumsum(f(m) * (1 + e + vib)) / SR
        y += sum(np.sin(k * p + k * e * 900) / k**1.35 for k in range(1, 9))
    return y / 4 * np.minimum(1, t / rise) ** 1.3 * np.minimum(1, (d - t) / 0.35)


def dha(hard=1.0):  # low side of the dholak: a drop in pitch
    t = T(0.42)
    p = 2 * np.pi * np.cumsum(72 + 46 * np.exp(-t * 26)) / SR
    return (np.sin(p) * np.exp(-t * 8.5) + 0.25 * rng.standard_normal(len(t)) * np.exp(-t * 160)) * hard


def na(hard=1.0):  # high side: a short ring
    t = T(0.2)
    return (np.sin(2 * np.pi * 415 * t) + 0.6 * np.sin(2 * np.pi * 655 * t) + 0.5 * rng.standard_normal(len(t)) * np.exp(-t * 90)) * np.exp(-t * 26) * hard


def ghungroo():
    t = T(0.16)
    return sum(np.sin(2 * np.pi * q * t + q) for q in (5200, 6370, 7450, 8810)) / 4 * np.exp(-t * 30)


# ---- opening: a harp run up into the first beat
for i, m in enumerate((50, 54, 57, 62, 66, 69, 74, 78, 81, 86)):
    put(0.12 + i * 0.1, pluck(m, 1.6, 0.7), -0.5 + 0.1 * i, 0.085)
for m in (62, 66, 69, 74):
    put(0.2, strings(m, IN + 0.25, 0.95), 0, 0.045)

# ---- chords, four beats each: D  Bm  Em  A  G  D/F#  Em-A  D
CH = [(50, 62, 66, 69), (47, 62, 66, 71), (52, 59, 64, 67), (45, 61, 64, 69), (43, 62, 67, 71), (42, 62, 66, 69), (45, 61, 67, 69), (50, 62, 66, 69)]
TOP = [(78, 81), (78, 83), (79, 83), (76, 81), (83, 86), (81, 78), (79, 76), (78, 74)]  # the high violins move twice in every bar
for i, c in enumerate(CH):
    t0 = IN + i * 4 * B
    for j, n in enumerate(c):
        put(t0, strings(n, 4 * B + 0.3), (-0.3, -0.5, 0.4, 0.6)[j], 0.05 if j else 0.075)
    for j, n in enumerate(TOP[i]):
        put(t0 + j * 2 * B, strings(n, 2 * B + 0.22, 0.2), 0.35, 0.042)
        put(t0 + j * 2 * B, strings(n - 12, 2 * B + 0.22, 0.2), -0.35, 0.034)
    # keherwa-like dholak: dha ge na ti | na ke dhi na
    for q, (kind, h) in enumerate((("b", 1), ("b", 0.5), ("h", 0.8), ("h", 0.45), ("h", 0.7), ("h", 0.35), ("b", 0.8), ("h", 0.75))):
        put(t0 + q * 0.5 * B, dha(h) if kind == "b" else na(h), -0.1 if kind == "b" else 0.15, 0.24 if kind == "b" else 0.085)
    for q in (1, 3):
        for s in (0, 0.03):
            put(t0 + q * B + s, ghungroo(), 0.45, 0.05)
    if i % 2:  # mandolin tremolo answers on every second bar
        for q in range(12):
            n = (c[3] + 12, c[2] + 12, c[3] + 12)[q // 4]
            put(t0 + 2 * B + q * B / 6, pluck(n, 0.4, 1.3), 0.5, 0.045 + 0.02 * (q % 2 == 0))

# ---- the tune
for phrase in (
    [(0, 78, 1.5), (1.5, 81, 0.5), (2, 83, 0.5), (2.5, 81, 1.5)],
    [(4, 78, 0.5), (4.5, 79, 0.5), (5, 78, 0.5), (5.5, 76, 0.5), (6, 74, 1.8)],
    [(8, 76, 1), (9, 79, 1), (10, 83, 0.5), (10.5, 81, 0.5), (11, 79, 0.9)],
    [(12, 81, 0.5), (12.5, 79, 0.5), (13, 78, 0.5), (13.5, 76, 2.2)],
    [(16, 83, 1.5), (17.5, 86, 0.5), (18, 85, 0.5), (18.5, 83, 1.4)],
    [(20, 81, 1), (21, 78, 0.5), (21.5, 79, 0.5), (22, 81, 1.8)],
    [(24, 79, 0.75), (24.75, 78, 0.25), (25, 76, 1), (26, 73, 0.5), (26.5, 76, 0.5), (27, 78, 0.5), (27.5, 76, 0.4)],
    [(28, 74, 3.2)],
):
    put(IN + phrase[0][0] * B, bansuri(phrase), 0.0, 0.2)

wet, src = np.zeros_like(out), sosfilt(butter(1, 5000, "low", fs=SR, output="sos"), out, axis=0)  # a hall
for d, g in ((0.029, 0.26), (0.043, 0.24), (0.071, 0.2), (0.113, 0.17), (0.173, 0.13), (0.251, 0.1), (0.367, 0.07), (0.509, 0.045)):
    n = int(d * SR)
    wet[n:] += src[:-n, ::-1] * g
y = np.tanh((out + wet) * 1.25)
y *= 0.7 / np.abs(y).max()
y[-int(SR * 1.4) :] *= np.linspace(1, 0, int(SR * 1.4))[:, None]
to = Path(__file__).parent / "sounds/romantic.wav"
sf.write(to, y, SR, subtype="PCM_16")
print(to.name, round(len(y) / SR, 2), "s, first beat at", IN)
