"""Stand-in sound effects for the flush and paper episodes, made from scratch (no licence needed).
Used until the maker picks real ones. Usage: python studio/make_stand_ins.py"""
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

SR, rng = 48000, np.random.default_rng(5)
EP = Path(__file__).resolve().parent.parent / "episodes"
tm = lambda d: np.arange(int(SR * d)) / SR
noise = lambda d: rng.normal(0, 1, int(SR * d))
def filt(x, c, k="band", o=2): return sosfilt(butter(o, c, k, fs=SR, output="sos"), x)
def save(ep, name, y, peak=0.8):
    y = y / np.abs(y).max() * peak
    k = 200; y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k)
    out = EP / ep / "sounds"; out.mkdir(exist_ok=True); sf.write(out / f"{name}.wav", y, SR)
def bubbles(d, rate, lo, hi):
    y = np.zeros(int(SR * d))
    for t0 in rng.uniform(0, d - 0.15, int(rate * d)):
        t = tm(rng.uniform(0.04, 0.12)); f = rng.uniform(lo, hi)
        b = np.sin(2 * np.pi * (f * t + f * 2.2 * t * t)) * np.exp(-t * 30) * rng.uniform(0.3, 1)
        i = int(t0 * SR); y[i:i + len(b)] += b[: len(y) - i]
    return y

F, K = "ep05_dilli_flush", "ep06_kagaz_42"
# button click
t = tm(0.09); click = filt(noise(0.09), [1500, 6000]) * np.exp(-t * 160) + 0.7 * np.sin(2 * np.pi * 210 * t) * np.exp(-t * 70)
save(F, "button", click)
# the giant flush: rush of water that swells, gurgles and is then cut dead by the mix
t = tm(1.4); env = np.minimum(1, t / 0.12) * (0.75 + 0.25 * np.sin(2 * np.pi * 5 * t))
save(F, "flush", filt(noise(1.4), [180, 2600]) * env + 0.8 * filt(noise(1.4), 140, "low") * env * 3 + 1.1 * bubbles(1.4, 60, 160, 520), 0.95)
# toilet gurgle loop, 3.8 s
save(F, "gurgle", bubbles(3.8, 26, 90, 340) + 0.12 * filt(noise(3.8), [90, 500]) * (1 + np.sin(2 * np.pi * 1.7 * tm(3.8))), 0.8)
# pipe creak, rising
t = tm(2.6); f = 85 + 60 * (t / 2.6) ** 2 + 14 * np.sin(2 * np.pi * 2.3 * t)
saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
save(F, "creak", filt(saw, [300, 1500]) * (0.3 + 0.7 * (np.sin(2 * np.pi * 3.1 * t) > -0.2)) * (0.4 + t / 2.6), 0.6)
# water burst: boom and roar
t = tm(2.4)
save(F, "burst", 2.2 * np.sin(2 * np.pi * (70 * t - 12 * t * t)) * np.exp(-t * 4) + filt(noise(2.4), [150, 4500]) * np.minimum(1, t / 0.02) * np.exp(-t * 1.3) * 1.3 + 0.4 * bubbles(2.4, 40, 200, 700), 0.95)
# bucket filling
t = tm(0.85); save(F, "pour", filt(noise(0.85), [500, 3000]) * np.minimum(1, t / 0.05) + 0.8 * bubbles(0.85, 50, 300, 900), 0.6)
# paper fold: two quick rustles and a crease
def rustle(d, a=1.0):
    t = tm(d); g = np.repeat(rng.uniform(0.1, 1, int(d * 90) + 1), SR // 90 + 1)[: len(t)]
    return filt(noise(d), [1800, 9000]) * g * np.sin(np.pi * t / d) * a
y = np.concatenate([rustle(0.22), rustle(0.10, 0.4)]); y[int(0.2 * SR):int(0.2 * SR) + 900] += filt(noise(900 / SR), [900, 5000]) * np.linspace(3, 0, 900) ** 1
save(K, "fold", y, 0.75)
# paper tower shooting up
t = tm(1.0); save(K, "riffle", filt(noise(1.0), [900, 6000]) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (18 * t + 22 * t * t)))) * np.sin(np.pi * t) ** 0.6, 0.7)
# cup smash
t = tm(0.5); y = filt(noise(0.5), [2500, 11000]) * np.exp(-t * 16)
for q in (2300, 3170, 4120, 5230): y += 0.5 * np.sin(2 * np.pi * q * t + q) * np.exp(-t * rng.uniform(12, 25))
save(K, "smash", y, 0.7)
# metal shutter: rattle up, slam down
t = tm(0.35); r = sum(np.sin(2 * np.pi * q * t) for q in (410, 730, 1190)) * 0.2 + filt(noise(0.35), [600, 5000])
save(K, "shutter_up", r * (np.sin(2 * np.pi * 30 * t) > 0), 0.5)
t = tm(0.7); y = filt(noise(0.7), [200, 4000]) * np.exp(-t * 14) * 1.5 + np.sin(2 * np.pi * 75 * t) * np.exp(-t * 11) * 1.6
for q in (330, 517, 842, 1310): y += 0.35 * np.sin(2 * np.pi * q * t) * np.exp(-t * 9)
save(K, "slam", y, 0.95)
# counter bell, one clear ding
t = tm(1.1); save(K, "bell", sum(a * np.sin(2 * np.pi * q * t) * np.exp(-t * k) for q, a, k in ((2093, 1, 4), (4210, 0.5, 7), (6370, 0.25, 11))), 0.6)
print("stand-in sounds written")
