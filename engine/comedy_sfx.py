"""Comedy sound kit, SYNTHESISED in numpy: 100% original (no licence questions), endless variations, and every
note can be placed exactly on an on-screen action ("mickey-mousing", how classic cartoons were scored).

Owner (2026-12-12): "comedy scenes should sound funny by music as well - funky comedy sounds on the moments that
need it". The free CC0 library (agent-video-editor) has pops/whooshes/thuds but none of the classic cartoon
instruments, so they are built here: slide whistle, boing, xylophone, pizzicato (Karplus-Strong), sad trombone,
brass ta-da, bonk, cymbal, rimshot, record scratch, bird tweets, clown honk, zip, boop, squeak, drum roll.
All functions return float32 mono at 48 kHz, peak ~0.85.
"""
import math

import numpy as np

SR = 48000
RNG = np.random.default_rng(11)


def T(d):
    return np.arange(int(d * SR)) / SR


def norm(x, peak=0.85):
    m = np.abs(x).max()
    return (x / m * peak).astype(np.float32) if m > 0 else x.astype(np.float32)


def fade(x, a=0.005, r=0.02):
    n = len(x)
    e = np.ones(n)
    na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return x * e


def band(x, lo=None, hi=None):
    """Brick-ish band-pass in the frequency domain (fine for short one-shot sounds)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.ones_like(f)
    if lo:
        m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi:
        m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x))


def phase(freq):
    return 2 * np.pi * np.cumsum(freq) / SR


def ss(k):
    k = np.clip(k, 0, 1)
    return k * k * (3 - 2 * k)


def hz(note):
    names = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
             "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
    n, o = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((names[n] + 12 * (o + 1) - 69) / 12)


def mix(parts, total=None):
    """parts: [(signal, start_seconds, gain)] -> one signal."""
    end = max(int(s * SR) + len(x) for x, s, g in parts)
    out = np.zeros(max(end, int((total or 0) * SR)), np.float32)
    for x, s, g in parts:
        i = int(s * SR)
        out[i:i + len(x)] += x * g
    return out


# ------------------------------------------------------------------ instruments
def slide_whistle(f0, f1, dur, vibrato=True):
    t = T(dur)
    f = f0 * (f1 / f0) ** ss(t / dur)
    if vibrato:
        f = f * (1 + 0.012 * np.sin(2 * np.pi * 6 * t))
    p = phase(f)
    y = np.sin(p) + 0.08 * np.sin(2 * p) + 0.03 * np.sin(3 * p)
    y += band(RNG.standard_normal(len(t)), 1800, 6000) * 0.035                     # breath
    return norm(fade(y, 0.02, 0.06), 0.7)


def boing(dur=0.85, f0=120):
    t = T(dur)
    f = f0 * (1.65 - 0.65 * np.exp(-9 * t)) * (1 + 0.45 * np.exp(-3.5 * t) * np.sin(2 * np.pi * 8.5 * t))
    p = phase(f)
    y = np.sin(p) + 0.55 * np.sin(2 * p) + 0.3 * np.sin(3.01 * p) + 0.15 * np.sin(5.2 * p)
    return norm(fade(y * np.exp(-2.6 * t), 0.004, 0.05))


def xylo(freq, dur=0.5):
    t = T(dur)
    y = (np.sin(2 * np.pi * freq * t) * np.exp(-7 * t) + 0.35 * np.sin(2 * np.pi * 3.98 * freq * t) * np.exp(-16 * t)
         + 0.12 * np.sin(2 * np.pi * 9.1 * freq * t) * np.exp(-30 * t))
    y += RNG.standard_normal(len(t)) * np.exp(-220 * t) * 0.25                       # mallet click
    return norm(fade(y, 0.001, 0.03), 0.6)


def xylo_run(notes, step=0.05):
    return norm(mix([(xylo(hz(n), 0.45), i * step, 1.0) for i, n in enumerate(notes)]), 0.7)


def pizz(freq, dur=0.5, damp=0.996):
    """Karplus-Strong plucked string: sounds like a real pizzicato / upright bass."""
    n, N = int(dur * SR), max(2, int(SR / freq))
    buf = RNG.uniform(-1, 1, N)
    out = np.empty(n, np.float64)
    for i in range(n):
        j = i % N
        out[i] = buf[j]
        buf[j] = damp * 0.5 * (buf[j] + buf[(j + 1) % N])
    return norm(fade(band(out, 40, 4000), 0.001, 0.05), 0.75)


def brass(freq, dur, vib_end=0.0, bright=1.0):
    """Muted-brass voice: additive saw with a time-varying low-pass ('wah'), a small scoop into the note,
    optional vibrato that grows over the note (the classic sad-trombone wobble)."""
    t = T(dur)
    vib = vib_end * ss(t / dur) * np.sin(2 * np.pi * 5.3 * t)
    f = freq * (1 - 0.035 * np.exp(-28 * t)) * (1 + vib)
    p = phase(f)
    cutoff = (500 + 1700 * bright * (1 - np.exp(-t * 30)) * np.exp(-t * 1.6)) + 1e-3
    y = np.zeros_like(t)
    for k in range(1, 19):
        y += (1 / k) * np.sin(k * p) / (1 + (k * freq / cutoff) ** 2)
    return fade(y, 0.025, 0.08)


def sad_trombone():
    notes, durs = ("Bb3", "A3", "Ab3", "G3"), (0.34, 0.34, 0.34, 1.35)
    parts, t0 = [], 0.0
    for n, d in zip(notes, durs):
        parts.append((brass(hz(n), d, vib_end=0.03 if d > 1 else 0.0), t0, 1.0))
        t0 += d + 0.03
    return norm(mix(parts), 0.8)


def ta_da():
    hit = [(brass(hz(n), 0.14, bright=1.3), 0.0, 1.0) for n in ("C4", "E4", "G4")]
    held = [(brass(hz(n), 0.75, vib_end=0.008, bright=1.3), 0.17, 1.0) for n in ("C4", "E4", "G4", "C5")]
    return norm(mix(hit + held), 0.8)


def bonk():
    t = T(0.35)
    f = 430 * (1 + 0.7 * np.exp(-55 * t))
    p = phase(f)
    y = np.sin(p) * np.exp(-17 * t) + 0.45 * np.sin(2.7 * p) * np.exp(-32 * t)
    y += np.sin(2 * np.pi * 85 * t) * np.exp(-22 * t) * 0.8                          # body thump
    y += RNG.standard_normal(len(t)) * np.exp(-300 * t) * 0.4
    return norm(fade(y, 0.001, 0.03), 0.9)


def cymbal(dur=1.5, decay=2.8):
    t = T(dur)
    y = band(RNG.standard_normal(len(t)), 3000, 15000) * np.exp(-decay * t) * (1 + 0.15 * np.sin(2 * np.pi * 11 * t))
    return norm(fade(y, 0.002, 0.2), 0.55)


def tom(f0, dur=0.3):
    t = T(dur)
    f = f0 * (1 + 0.5 * np.exp(-30 * t))
    y = np.sin(phase(f)) * np.exp(-11 * t) + RNG.standard_normal(len(t)) * np.exp(-60 * t) * 0.15
    return norm(fade(y, 0.001, 0.02), 0.8)


def snare(dur=0.18):
    t = T(dur)
    y = band(RNG.standard_normal(len(t)), 900, 7000) * np.exp(-24 * t) + np.sin(2 * np.pi * 190 * t) * np.exp(-30 * t) * 0.5
    return norm(fade(y, 0.001, 0.02), 0.7)


def rimshot():
    """Ba-dum-tss."""
    return norm(mix([(tom(210), 0.0, 0.9), (tom(150), 0.17, 0.9), (snare(), 0.36, 0.8), (cymbal(0.9, 4.5), 0.36, 0.9)]))


def record_scratch(dur=0.5):
    t = T(dur)
    src_t = T(2.0)
    src = np.sin(2 * np.pi * 220 * src_t) * 0.5 + np.sin(2 * np.pi * 330 * src_t) * 0.3 + \
        band(RNG.standard_normal(len(src_t)), 300, 5000) * 0.4
    speed = 2.6 * np.sin(2 * np.pi * 2.1 * t) * (1 - t / dur * 0.4)                  # forward-back hand motion
    pos = np.clip(1.0 * SR + np.cumsum(speed), 0, len(src) - 2)
    y = np.interp(pos, np.arange(len(src)), src) * np.abs(np.sin(2 * np.pi * 2.1 * t)) ** 0.5
    return norm(fade(band(y, 200, 6000), 0.003, 0.04), 0.7)


def tweet(n=3):
    parts = []
    for i in range(n):
        t = T(0.07)
        f = 3200 + 1300 * ss(t / 0.07) + 180 * np.sin(2 * np.pi * 60 * t)
        y = np.sin(phase(f)) * np.sin(np.pi * t / 0.07)
        parts += [(y, i * 0.16, 1.0), (y, i * 0.16 + 0.08, 0.8)]
    return norm(mix(parts), 0.45)


def honk():
    t = T(0.22)
    y = np.sign(np.sin(2 * np.pi * 390 * t)) * 0.6 + np.sign(np.sin(2 * np.pi * 470 * t)) * 0.4
    y = band(y, 300, 2600)
    one = fade(y, 0.005, 0.03)
    return norm(mix([(one, 0, 1.0), (one, 0.28, 1.0)]), 0.6)


def zip_up(dur=0.25):
    t = T(dur)
    f = 300 * (2500 / 300) ** (t / dur)
    y = np.sin(phase(f)) * 0.6 + band(RNG.standard_normal(len(t)), 2000, 9000) * 0.3
    return norm(fade(y * np.sin(np.pi * t / dur), 0.003, 0.03), 0.6)


def boop(f0=900, f1=260, dur=0.12):
    t = T(dur)
    y = np.sin(phase(f0 * (f1 / f0) ** (t / dur))) * np.exp(-10 * t)
    return norm(fade(y, 0.002, 0.02), 0.7)


def squeak():
    t = T(0.05)
    one = np.sin(phase(1800 + 900 * t / 0.05)) * np.sin(np.pi * t / 0.05)
    return norm(mix([(one, 0, 1.0), (one, 0.09, 0.9)]), 0.4)


def drumroll(dur=1.0):
    parts, k = [], 0
    while k * 0.034 < dur:
        parts.append((snare(0.08), k * 0.034, 0.3 + 0.7 * (k * 0.034 / dur)))
        k += 1
    return norm(mix(parts), 0.6)


def kick():
    t = T(0.3)
    y = np.sin(phase(55 * (1 + 2.2 * np.exp(-40 * t)))) * np.exp(-9 * t)
    return norm(fade(y, 0.001, 0.02), 0.9)


def hat(open_=False):
    d = 0.32 if open_ else 0.05
    t = T(d)
    y = band(RNG.standard_normal(len(t)), 6000, 15000) * np.exp(-(8 if open_ else 75) * t)
    return norm(fade(y, 0.001, 0.01), 0.35)


def clav(notes, dur=0.11):
    """Short muted chord stab (funk 'chk')."""
    return norm(mix([(pizz(hz(n), dur + 0.08, damp=0.985)[:int(dur * SR)], 0, 1.0) for n in notes]), 0.5)


def waltz(dur, bpm=150):
    """Oom-pah-pah waltz with the opening of 'The Blue Danube' (Johann Strauss II, 1866 - public domain; this
    performance is synthesised here). For 'graceful' gags: skating, floating, dancing."""
    beat = 60 / bpm
    bar = 3 * beat
    mel = [(0, 0, "D4"), (0, 1, "D4"), (0, 2, "F#4"), (1, 0, "A4"), (2, 1, "A5"), (2, 2, "A5"), (3, 1, "F#5"),
           (3, 2, "F#5"), (4, 0, "D4"), (4, 1, "D4"), (4, 2, "F#4"), (5, 0, "A4"), (6, 1, "A5"), (6, 2, "A5"),
           (7, 1, "G5"), (7, 2, "G5"), (8, 0, "C#4"), (8, 1, "C#4"), (8, 2, "E4"), (9, 0, "B4"), (10, 1, "B5"),
           (10, 2, "B5"), (11, 1, "G5"), (11, 2, "G5"), (12, 0, "C#4"), (12, 1, "C#4"), (12, 2, "E4"),
           (13, 0, "B4"), (14, 1, "B5"), (14, 2, "B5"), (15, 1, "F#5"), (15, 2, "F#5")]
    parts, t0 = [], 0.0
    while t0 < dur:
        for b in range(16):
            tb = t0 + b * bar
            if tb >= dur:
                break
            root, fifth, chord = ("D2", "A2", ["D4", "F#4", "A4"]) if b < 8 else ("A1", "E2", ["C#4", "E4", "G4"])
            parts.append((pizz(hz(root if b % 2 == 0 else fifth), 0.45), tb, 0.7))
            for k in (1, 2):
                parts.append((clav(chord, 0.1), tb + k * beat, 0.35))
        for b, bt, n in mel:
            tt = t0 + b * bar + bt * beat
            if tt < dur:
                parts.append((xylo(hz(n), 0.6), tt, 0.55))
        t0 += 16 * bar
    return norm(mix(parts, dur)[:int(dur * SR)], 0.65)


def coo(n=3, laugh=False):
    """Pigeon coos; laugh=True gives a quick bubbling 'heh-heh-heh' coo."""
    parts = []
    for i in range(n):
        d = 0.16 if laugh else 0.32
        t = T(d)
        f = (520 if laugh else 420) * (1 + 0.25 * np.sin(np.pi * t / d)) * (1 + 0.04 * np.sin(2 * np.pi * 28 * t))
        y = np.sin(phase(f)) * np.sin(np.pi * t / d) ** 0.7
        y = band(y + 0.2 * np.sin(2 * phase(f)), 200, 2500)
        parts.append((y, i * (0.19 if laugh else 0.42), 1.0))
    return norm(mix(parts), 0.5)


def bird_laugh(dur=1.3, f0=620.0):
    """Cartoon bird chuckle: breathy 'heh' syllables, each falling in pitch, in an uneven run that drifts down,
    ending on a wheezy squeak. Reads as LAUGHING (coo() is just cooing)."""
    rng = np.random.default_rng(11)
    parts, t0, i = [], 0.0, 0
    while t0 < dur - 0.3:
        d = 0.11 + 0.03 * rng.random()
        t = T(d)
        f = f0 * (1 - 0.035 * i) * (1.15 - 0.3 * t / d)
        ph = phase(f)
        y = sum(np.sin(k * ph) / k for k in range(1, 8))
        y = band(y, 350, 3200)
        env = np.minimum(1, t / 0.01) * np.exp(-t / (d * 0.45))
        h = band(rng.standard_normal(len(t)), 1800, 7000) * np.exp(-t / 0.025) * 0.35
        parts.append(((y * env + h).astype(np.float32), t0, 1.0))
        t0 += d + 0.05 + 0.03 * abs(np.sin(i * 0.9))
        i += 1
    tw = T(0.22)
    w = np.sin(phase(900 + 900 * tw / 0.22)) * np.sin(np.pi * tw / 0.22) * 0.5
    w = w + band(rng.standard_normal(len(tw)), 2000, 6000) * 0.15 * np.sin(np.pi * tw / 0.22)
    parts.append((w.astype(np.float32), t0 + 0.05, 0.8))
    return norm(mix(parts), 0.6)


def shaker(n=2):
    """'shk-shk' of salt being shaken."""
    parts = []
    for i in range(n):
        t = T(0.09)
        y = band(RNG.standard_normal(len(t)), 3500, 11000) * np.sin(np.pi * t / 0.09)
        parts.append((y, i * 0.12, 1.0))
    return norm(mix(parts), 0.4)


def clank():
    """Metal spike / heavy boot on ice."""
    t = T(0.25)
    y = (np.sin(2 * np.pi * 1180 * t) + 0.6 * np.sin(2 * np.pi * 2650 * t) + 0.4 * np.sin(2 * np.pi * 4100 * t)) \
        * np.exp(-14 * t) + RNG.standard_normal(len(t)) * np.exp(-90 * t) * 0.4
    return norm(fade(y, 0.001, 0.03), 0.55)


def reel(dur=1.0):
    """Fishing reel spinning out: fast clicks rising in rate."""
    parts, t = [], 0.0
    while t < dur:
        parts.append((band(RNG.standard_normal(int(0.006 * SR)), 2000, 9000), t, 1.0))
        t += 0.05 - 0.035 * (t / dur)
    return norm(mix(parts, dur), 0.45)


def creak(dur=0.6):
    """Door hinge creak."""
    t = T(dur)
    f = 300 + 180 * np.sin(np.pi * t / dur) + 40 * np.sin(2 * np.pi * 9 * t)
    y = band(np.sign(np.sin(phase(f))) * 0.6 + RNG.standard_normal(len(t)) * 0.1, 400, 3000)
    return norm(fade(y * np.sin(np.pi * t / dur), 0.01, 0.05), 0.35)


def hiss(dur=1.5):
    """Steam / pouring hiss: band-limited noise with a soft attack."""
    t = T(dur)
    x = band(np.random.default_rng(7).standard_normal(len(t)).astype(np.float32), 2500, 9000)
    x *= np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.4)
    return norm(x, 0.5)


def hum(dur=3.0, f=82.0):
    """Deep electric hum with a slow throb (a giant magnet switching on)."""
    t = T(dur)
    x = 0.6 * np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) + 0.15 * np.sin(2 * np.pi * 3 * f * t)
    x *= 0.75 + 0.25 * np.sin(2 * np.pi * 5 * t)
    x *= np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.3)
    return norm(x, 0.7)


def galop(dur, bpm=156):
    """Original fast 2/4 galop in C (oom-pah bass, offbeat stabs, a bouncy xylophone line): chorus-line chaos."""
    beat = 60 / bpm
    e = beat / 2
    mel = ["G5", "G5", "A5", "G5", "E5", "C5", "E5", "G5", "F5", "F5", "G5", "F5", "D5", "B4", "D5", "F5",
           "E5", "E5", "F5", "E5", "C5", "G4", "C5", "E5", "D5", "F5", "E5", "D5", "C5", None, "G4", None]
    harm = [("C2", "G2", ["C4", "E4", "G4"])] * 2 + [("G1", "D2", ["B3", "F4", "G4"])] * 2 +            [("C2", "G2", ["C4", "E4", "G4"])] * 2 + [("G1", "D2", ["B3", "F4", "G4"]), ("C2", "G2", ["C4", "E4", "G4"])]
    parts, t0 = [], 0.0
    while t0 < dur:
        for b in range(8):
            tb = t0 + b * 2 * beat
            root, fifth, chord = harm[b]
            parts.append((pizz(hz(root), 0.3), tb, 0.75))
            parts.append((pizz(hz(fifth), 0.3), tb + beat, 0.6))
            for k in (1, 3):
                parts.append((clav(chord, 0.08), tb + k * e, 0.3))
            parts.append((kick(), tb, 0.5))
            parts.append((snare(0.12), tb + beat, 0.35))
            for k in range(4):
                n = mel[b * 4 + k]
                if n:
                    parts.append((xylo(hz(n), 0.35), tb + k * e, 0.5))
        t0 += 16 * beat
    return norm(mix(parts, dur)[:int(dur * SR)], 0.65)


def scrape(dur=0.25):
    """A shovel scraping into snow."""
    t = T(dur)
    x = band(np.random.default_rng(3).standard_normal(len(t)), 700, 3500) * (1 - t / dur) ** 1.5
    return norm(x * np.minimum(1, t / 0.01), 0.55)


def yip(n=1, f0=900.0):
    """A little dog's bark: yip! (n of them)."""
    rng = np.random.default_rng(13)
    parts = []
    for i in range(n):
        t = T(0.13)
        f = f0 * (1.1 - 0.4 * t / 0.13) * (1 + 0.05 * i)
        y = sum(np.sin(k * phase(f)) / k for k in range(1, 6))
        y = band(y + 0.6 * rng.standard_normal(len(t)), 500, 4500) * np.sin(np.pi * t / 0.13) ** 0.6
        parts.append((y.astype(np.float32), i * 0.2, 1.0))
    return norm(mix(parts), 0.6)


def sniff(n=3):
    """Sniff-sniff-sniff (a dog investigating)."""
    rng = np.random.default_rng(14)
    parts = []
    for i in range(n):
        t = T(0.07)
        y = band(rng.standard_normal(len(t)), 1800, 6500) * np.sin(np.pi * t / 0.07)
        parts.append((y.astype(np.float32), i * 0.13, 1.0))
    return norm(mix(parts), 0.45)


def crunch(n=4):
    """Munch-crunch (carrot being eaten)."""
    rng = np.random.default_rng(15)
    parts = []
    for i in range(n):
        t = T(0.09)
        y = band(rng.standard_normal(len(t)), 300, 5000) * np.exp(-t / 0.025)
        parts.append((y.astype(np.float32), i * 0.16 + rng.uniform(0, 0.04), rng.uniform(0.6, 1.0)))
    return norm(mix(parts), 0.55)


def deflate(dur=2.6):
    """A balloon (or an inflatable snowman) letting its air out, squealing and zooming about."""
    t = T(dur)
    rng = np.random.default_rng(16)
    f = 780 * (1 + 0.25 * np.sin(2 * np.pi * 1.3 * t)) * (1 + 0.12 * np.sin(2 * np.pi * 31 * t)) * (1 - 0.35 * t / dur)
    y = 0.6 * np.sin(phase(f)) + 0.35 * band(rng.standard_normal(len(t)), 1500, 7000)
    y *= np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.25)
    return norm(y, 0.6)


def _fit(x, n):
    """Pad or cut a signal to n samples."""
    return np.pad(x, (0, max(0, n - len(x))))[:n]


def thwump():
    """A lump of snow landing."""
    t = T(0.35)
    x = band(np.random.default_rng(4).standard_normal(len(t)), 90, 900) * np.exp(-t / 0.07)
    return norm(x + 0.6 * _fit(kick(), len(t)), 0.7)


def motor(dur=2.0, f=46.0, rough=1.0):
    """Small petrol engine (snow-blower): buzzy, throbbing."""
    t = T(dur)
    ph = phase(f * (1 + 0.03 * np.sin(2 * np.pi * 3 * t)))
    x = sum(np.sin(k * ph) / k for k in range(1, 12)) * (0.8 + 0.2 * np.sin(2 * np.pi * 17 * t))
    x = band(x, 50, 2600) + rough * 0.25 * band(np.random.default_rng(5).standard_normal(len(t)), 300, 3000)
    return norm(x * np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.1), 0.6)


def sputter(dur=1.2):
    """An engine coughing and dying."""
    t = T(dur)
    f = 46 * (1 - 0.6 * t / dur)
    x = sum(np.sin(k * phase(f)) / k for k in range(1, 10))
    gate = (np.sin(2 * np.pi * (6 - 4 * t / dur) * t) > -0.2).astype(np.float32)
    return norm(band(x, 40, 2000) * gate * (1 - t / dur), 0.55)


def pull_cord(start=False):
    """Pull-start cord: zip + a cough (or a roar if start=True)."""
    z = zip_up(0.22)
    c = sputter(0.5) if not start else motor(0.6)
    return mix([(z, 0, 1.0), (c, 0.18, 0.8)])


def vacuum(dur=2.0, rise=0.0):
    """Vacuum cleaner: motor whine + hiss; rise > 0 makes it strain higher (bloating)."""
    t = T(dur)
    f = 180 * (1 + rise * t / dur)
    x = 0.5 * np.sin(phase(f)) + 0.3 * np.sin(phase(2 * f)) + 0.4 * band(np.random.default_rng(6).standard_normal(len(t)), 1500, 8000)
    return norm(x * np.minimum(1, t / 0.1) * np.minimum(1, (dur - t) / 0.1), 0.55)


def poof():
    """Soft explosion of powdery snow."""
    t = T(0.9)
    x = band(np.random.default_rng(8).standard_normal(len(t)), 120, 2500) * np.exp(-t / 0.18)
    return norm(x + 0.7 * _fit(kick(), len(t)), 0.75)


def tick_tock(n=4, step=0.5):
    """A watch ticking (alternating wood clicks)."""
    parts = []
    for i in range(n):
        t = T(0.04)
        f = 2400 if i % 2 == 0 else 1900
        parts.append((np.sin(phase(np.full(len(t), f))) * np.exp(-t / 0.008), i * step, 1.0))
    return norm(mix(parts), 0.5)


def air_brake():
    """Bus air brakes / doors: pssht."""
    t = T(0.7)
    x = band(np.random.default_rng(9).standard_normal(len(t)), 2000, 9000) * np.exp(-t / 0.16)
    return norm(x * np.minimum(1, t / 0.005), 0.6)


def diesel(dur=3.0, f=34.0):
    """Big bus engine rumble."""
    t = T(dur)
    x = sum(np.sin(k * phase(np.full(len(t), f))) / k for k in range(1, 14))
    x = band(x, 30, 1200) + 0.2 * band(np.random.default_rng(10).standard_normal(len(t)), 100, 1500)
    return norm(x * np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.4), 0.6)


def funky_bed(dur, bpm=114.6, start=0.0):
    """Funky comedy groove in C (drums, plucked bass with octave pops, clav stabs). Same key as every cue in this
    kit, and the tempo can be set so the eighth notes land exactly on a character's footsteps."""
    beat = 60 / bpm
    e, bar = beat / 2, beat * 4
    bass_a = [("C2", 0), ("C3", 1.5), ("C2", 2), ("Bb1", 3), ("C2", 4), ("Eb2", 5.5), ("F2", 6), ("G2", 7)]
    bass_b = [("F1", 0), ("F2", 1.5), ("F1", 2), ("Eb2", 3), ("F1", 4), ("A1", 5.5), ("Bb1", 6), ("B1", 7)]
    chords = (["E3", "Bb3", "D4"], ["A3", "Eb4", "G4"])          # C9 and F9 shells
    parts, b = [], 0
    while start + b * bar < dur:
        t0 = start + b * bar
        two = b % 4 == 2
        for k in (0, 3, 4):
            parts.append((kick(), t0 + k * e, 0.8))
        for k in (2, 6):
            parts.append((snare(), t0 + k * e, 0.5))
        for k in range(8):
            parts.append((hat(k == 7), t0 + k * e, 0.22 if k % 2 == 0 else 0.36))
        for n, k in (bass_b if two else bass_a):
            parts.append((pizz(hz(n), 0.32, damp=0.994), t0 + k * e, 0.6))
        for k in (1, 3.5, 5, 7.5):
            parts.append((clav(chords[1] if two else chords[0]), t0 + k * e, 0.2))
        b += 1
    return norm(mix(parts, dur)[:int(dur * SR)], 0.7)


KIT = {
    "slide whistle up": lambda: slide_whistle(500, 1400, 0.6),
    "slide whistle down": lambda: slide_whistle(1300, 280, 1.2),
    "boing": boing,
    "xylophone run up": lambda: xylo_run(["C5", "D5", "E5", "G5", "A5", "C6", "D6", "E6"]),
    "xylophone run down (falling)": lambda: xylo_run(["E6", "D6", "C6", "A5", "G5", "E5", "D5", "C5"]),
    "pizzicato tiptoe": lambda: mix([(pizz(hz(n)), i * 0.22, 1.0) for i, n in enumerate(["C4", "G3", "C4", "G3"])]),
    "walking bass (pizz)": lambda: mix([(pizz(hz(n)), i * 0.26, 1.0) for i, n in enumerate(["C3", "E3", "G3", "A3",
                                                                                          "G3", "E3"])]),
    "sad trombone": sad_trombone,
    "ta-da (brass)": ta_da,
    "bonk": bonk,
    "cymbal crash": cymbal,
    "rimshot (ba-dum-tss)": rimshot,
    "record scratch": record_scratch,
    "birds tweeting (dizzy)": lambda: tweet(4),
    "clown honk": honk,
    "zip (run off)": zip_up,
    "boop": boop,
    "squeak": squeak,
    "drum roll": drumroll,
}


if __name__ == "__main__":                                     # audition track: every sound, 0.8 s apart
    import subprocess
    import soundfile as sf
    from pathlib import Path
    out = Path("C:/Users/Home/Desktop/Youtube/cartoon_examples")
    parts, t, lines = [], 0.5, []
    for name, fn in KIT.items():
        x = fn()
        parts.append((x, t, 0.9))
        lines.append(f"{int(t // 60)}:{t % 60:04.1f}  {name}")
        t += len(x) / SR + 0.8
    wav = Path(__file__).parent / "out" / "kit.wav"
    sf.write(wav, mix(parts, t + 0.5), SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-b:a", "192k", str(out / "comedy_sound_kit.mp3")],
                   check=True)
    (out / "comedy_sound_kit_list.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
