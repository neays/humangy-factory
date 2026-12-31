# HUMANGY sound: original music bed + SFX synthesized with numpy/scipy (no copyrighted audio).
# usage: python3 audio.py SHOTS OUT.wav [voice.wav]
import sys, os, importlib, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SR = 48000


def env(n, a=0.005, d=0.25):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def pluck(freq, dur=0.5, bright=1.0):
    t = np.arange(int(dur * SR)) / SR
    s = (np.sin(2 * np.pi * freq * t) + 0.35 * bright * np.sin(4 * np.pi * freq * t) + 0.12 * np.sin(6 * np.pi * freq * t + 0.3))
    return s * env(len(t), 0.003, dur * 0.35)


def marimba(freq, dur=0.6):
    t = np.arange(int(dur * SR)) / SR
    s = np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.22) + 0.3 * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-t / 0.04)
    return s * np.minimum(1, t / 0.002)


def noise(n, seed=0):
    return np.random.default_rng(seed).standard_normal(n)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)


def music(dur, bpm=116):
    n = int(dur * SR); out = np.zeros(n + 3 * SR)
    beat = 60 / bpm
    C = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [(60, 64, 67), (55, 59, 62), (57, 60, 64), (53, 57, 60)]      # C G Am F
    mel = [76, 79, 81, 79, 76, 74, 72, 74, 76, 74, 72, 71, 72, 74, 76, 79]
    nb = int(dur / beat) + 2
    for b in range(nb):
        t0 = int(b * beat * SR); ch = prog[(b // 4) % 4]
        if b % 2 == 0:  # bass
            s = pluck(C(ch[0] - 24), 0.45, 0.5) * 0.55; out[t0:t0 + len(s)] += s
        for k, off in enumerate((0.0, 0.5)):   # offbeat chord plucks
            tt = int((b + off + 0.5 * (k == 1) * 0) * beat * SR) + (int(0.5 * beat * SR) if off else 0)
            if off:
                for m in ch:
                    s = pluck(C(m), 0.25, 0.8) * 0.13; out[tt:tt + len(s)] += s
        # marimba melody, 8th notes on some beats
        if b % 4 != 3:
            m = mel[b % len(mel)]; s = marimba(C(m), 0.5) * 0.22; out[t0:t0 + len(s)] += s
        # shaker
        for q in range(2):
            tt = t0 + int(q * 0.5 * beat * SR); s = bp(noise(int(0.06 * SR), b * 7 + q), 6000, 12000) * env(int(0.06 * SR), 0.002, 0.02) * (0.10 if q else 0.06)
            out[tt:tt + len(s)] += s
    out = out[:n]
    fade = np.minimum(1, np.arange(n) / (0.05 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.4 * SR))
    return out * fade


def sfx(kind, seed=0):
    if kind == 'pop':
        n = int(0.12 * SR); t = np.arange(n) / SR
        f = 900 * np.exp(-t * 18) + 380
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.035) * 0.55
    if kind == 'whoosh':
        n = int(0.42 * SR); x = noise(n, seed); t = np.arange(n) / SR
        sh = np.sin(np.pi * t / t[-1]) ** 2
        lo = bp(x, 300, 2500) * (1 - t / t[-1]) + bp(x, 1500, 7000) * (t / t[-1])
        return lo * sh * 0.35
    if kind == 'boing':
        n = int(0.5 * SR); t = np.arange(n) / SR
        f = 160 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 0.2) * 0.55
    if kind == 'squish':
        n = int(0.3 * SR); t = np.arange(n) / SR
        f = 500 - 900 * t
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bp(noise(n, 3), 400, 1500) * 0.3) * env(n, 0.01, 0.1) * 0.5
    if kind == 'drip':
        n = int(0.18 * SR); t = np.arange(n) / SR
        f = 700 + 1800 * t / t[-1]
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.05) * 0.45
    if kind == 'sparkle':
        out = np.zeros(int(0.7 * SR))
        for i, m in enumerate((84, 88, 91, 96)):
            s = marimba(440 * 2 ** ((m - 69) / 12), 0.4) * 0.22; o = int(i * 0.06 * SR); out[o:o + len(s)] += s
        return out
    if kind == 'thunk':
        n = int(0.25 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * (120 - 60 * t) * t) * 0.8 + bp(noise(n, 5), 200, 900) * 0.4) * env(n, 0.002, 0.05) * 0.6
    if kind == 'creak':
        n = int(0.6 * SR); t = np.arange(n) / SR
        f = 300 + 120 * np.sin(2 * np.pi * 1.5 * t)
        saw = ((np.cumsum(f) / SR) % 1.0) * 2 - 1
        return bp(saw * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * t)), 400, 2500) * np.sin(np.pi * t / t[-1]) * 0.35
    if kind == 'snore':
        n = int(0.8 * SR); t = np.arange(n) / SR
        return bp(noise(n, 9), 80, 400) * (0.5 + 0.5 * np.sin(2 * np.pi * 28 * t)) * np.sin(np.pi * t / t[-1]) ** 2 * 0.6
    if kind == 'stamp':
        n = int(0.3 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 70 * t) + bp(noise(n, 11), 100, 3000) * 0.6) * env(n, 0.001, 0.07) * 0.8
    raise ValueError(kind)


