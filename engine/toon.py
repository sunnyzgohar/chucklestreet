"""Tiny FREE cut-out cartoon engine (Pillow + numpy + ffmpeg, CPU only).

Human-feeling acting rules (owner feedback 2026-12-12: "expressions and 'ha ha'/'hm' feel AI; must be human but not
over the top"):
- expressions BLEND over ~0.3 s instead of snapping (animation-principles: slow in / slow out)
- blinks are irregular (2-5 s, sometimes double), eyes make small darts, lids squint in real smiles
- no spoken laughs/hums from TTS: reactions are acted with face + body, silence used as a comedic beat
- lip-sync is normalised per line and smoothed (fast attack, slower release), so mouths don't flicker
- subtitles drawn on every dialogue line + an .srt file for YouTube captions
Methods from the saved catalogue: stickman-video-director "code engine", synctoon mouth shapes,
animation-principles, ECC audio-design (music ducked under dialogue), -14 LUFS rule (lemo-opuscar).
"""
import math
import os
import random
import re
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

OL = (40, 30, 35)
FPS = 24
# Episodes render at 1280x720. Stills for thumbnails and the channel banner can ask for more pixels
# (design/thumbnails.py sets TOON_OUT=2560x1440 before importing the engine); everything below scales with F.
OUT_W, OUT_H = (int(v) for v in os.environ.get("TOON_OUT", "1280x720").lower().split("x"))
SS = 2
F = OUT_W * SS / 1600                    # logical canvas is 1600 x 900
RW, RH = int(1600 * F), int(900 * F)
SR, MSR = 24000, 48000
ROOT_DIR = Path(__file__).resolve().parent.parent
LIB = ROOT_DIR / "assets" / "audio"          # CC0 sound library (see assets/audio/LICENSES.md); sfx/ inside
TITLE_FONT = str(ROOT_DIR / "assets" / "fonts" / "Anton-Regular.ttf")
SUB_FONT = "C:/Windows/Fonts/segoeuib.ttf" if Path("C:/Windows/Fonts/segoeuib.ttf").exists() else TITLE_FONT
MODELS = "D:/yt_pipeline/models"


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def smooth(k):
    k = clamp(k)
    return k * k * (3 - 2 * k)


def lerp(a, b, k):
    return a + (b - a) * k


# ------------------------------------------------------------------ CLASSIC CARTOON STYLE (owner's choice 2026-12-12)
# Recipe ported from deenukhan/animation-styles "16 Cel line boil" (MIT): animate ON TWOS, ink outlines BOIL (4
# wobbled variants cycled every drawing), tapered BRUSH ink, one-tone CEL SHADING + highlight on big shapes, soft
# DROP SHADOW behind characters, painted GOUACHE background (wobbly edges, paper texture), faint dust specks.
STYLE = {"mode": "flat", "boil": True, "boil_amp": 1.5, "shade": True}   # mode: classic|flat|cutout
INK = (22, 18, 26)
_SEED = None                                    # set per drawing by render(); None = clean lines (backgrounds)


def _hash(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


def _noise(t, seed):
    i = math.floor(t)
    u = t - i
    k = u * u * (3 - 2 * u)
    return _hash(i + seed * 57) * (1 - k) + _hash(i + 1 + seed * 57) * k


def _shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def _subdiv(pts, closed, step=26.0):
    out = []
    n = len(pts)
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        m = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for j in range(m):
            out.append((x0 + (x1 - x0) * j / m, y0 + (y1 - y0) * j / m))
    if not closed:
        out.append(pts[-1])
    return out


def _ellipse_pts(x0, y0, x1, y1, n=44, a0=0.0, a1=360.0):
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (0 if a1 - a0 >= 360 else 1))]


def _rrect_pts(x0, y0, x1, y1, r):
    r = max(0.0, min(r, (x1 - x0) / 2, (y1 - y0) / 2))
    pts = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(6):
            ang = math.radians(a + 90 * k / 5)
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


class Pen:
    """Draws in logical 1600x900 coordinates, in the current STYLE['mode']:
      classic - ink outlines that BOIL (new wobble variant each drawing), tapered brush, cel shading
      flat    - flat vector: no outlines, clean geometric shapes, split-tone shading (one half darker)
      cutout  - paper cut-out: torn edges re-cut each drawing, no outlines, each piece jiggles like a puppet"""

    def __init__(self, img, f=F, ox=0.0, oy=0.0, boil="auto"):
        self.img = img
        self.d = ImageDraw.Draw(img)
        self.f, self.ox, self.oy = f, ox, oy
        self.mode = STYLE.get("mode", "classic")
        if boil != "auto":
            self.boil = boil
        elif self.mode == "flat" or not STYLE["boil"]:
            self.boil = None
        elif self.mode == "cutout":
            self.boil = _SEED if _SEED is not None else 0          # static backgrounds still have torn edges
        else:
            self.boil = _SEED
        self.moving = _SEED is not None
        self.k = 0                                # shape counter: each shape wobbles differently
        self.rots = []                            # stack of (pivot_x, pivot_y, cos, sin); outermost first
        self.rot = None                           # truthy while any rotation is active

    def rotate(self, px, py, deg):
        """Rotate everything drawn until rotate(..., 0) about (px, py) in logical coordinates (clears any stack)."""
        self.rots = []
        if abs(deg) >= 0.01:
            a = math.radians(deg)
            self.rots.append((px, py, math.cos(a), math.sin(a)))
        self.rot = self.rots[0] if self.rots else None

    def push_rotate(self, px, py, deg):
        """Nested rotation inside the current one (bend at the waist inside a whole-body tumble). Pivot is given in
        the inner (unrotated) coordinates. Always pair with pop_rotate()."""
        a = math.radians(deg)
        self.rots.append((px, py, math.cos(a), math.sin(a)))
        self.rot = self.rots[0]

    def pop_rotate(self):
        self.rots.pop()
        self.rot = self.rots[0] if self.rots else None

    def rotations_off(self):
        """Temporarily draw unrotated (returns the stack to hand back to rotations_on)."""
        saved, self.rots, self.rot = self.rots, [], None
        return saved

    def rotations_on(self, saved):
        self.rots = saved
        self.rot = saved[0] if saved else None

    def _r(self, x, y):
        for px, py, c, s_ in reversed(self.rots):      # innermost first
            dx, dy = x - px, y - py
            x, y = px + dx * c - dy * s_, py + dx * s_ + dy * c
        return x, y

    def P(self, *v):
        out = []
        for i, x in enumerate(v):
            out.append((x + (self.ox if i % 2 == 0 else self.oy)) * self.f)
        return out

    def pts(self, pts):
        out = []
        for x, y in pts:
            x, y = self._r(x, y)
            out.append(((x + self.ox) * self.f, (y + self.oy) * self.f))
        return out

    # -- line boil / torn paper
    def _wob(self, pts):
        if self.boil is None:
            return pts
        self.k += 1
        cut = self.mode == "cutout"
        amp = 3.2 if cut else STYLE["boil_amp"]
        if cut:                                    # small pieces (eyes, buttons) are cut neatly: roughness ~ size
            xs, ys = [q[0] for q in pts], [q[1] for q in pts]
            amp = min(amp, 0.045 * max(max(xs) - min(xs), max(ys) - min(ys), 1))
        s = self.boil * 7.3 + self.k * 3.1
        jx = jy = 0.0
        if cut and self.moving:                    # puppet pieces never sit exactly where they did
            jx = (_hash(self.boil * 13.7 + self.k) - 0.5) * 3.2
            jy = (_hash(self.boil * 29.3 + self.k) - 0.5) * 3.2
        fr = 0.9 if cut else 0.45                  # torn paper = busier edge than an ink line
        return [(x + jx + (_noise(i * fr, s) - 0.5) * 2 * amp, y + jy + (_noise(i * fr, s + 19) - 0.5) * 2 * amp)
                for i, (x, y) in enumerate(pts)]

    def _ink(self, pts, w, closed, fill=None):
        fill = fill or INK
        p = self.pts(pts)
        if self.boil is None or self.mode != "classic":
            seq = p + ([p[0]] if closed else [])
            ww = max(1, int(w * self.f))
            self.d.line(seq, fill=fill, width=ww, joint="curve")
            r = ww / 2
            for (x, y) in (seq[0], seq[-1]):       # round caps
                self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill)
            return
        n = len(p)
        seq = p + [p[0]] if closed else p
        s = self.boil * 5.0 + self.k
        for i in range(len(seq) - 1):
            t = i / max(1, len(seq) - 2)
            taper = 1.0 if closed else 0.45 + 0.55 * math.sin(math.pi * t) ** 0.7
            ww = w * self.f * taper * (0.85 + 0.3 * _noise(i / 4.0, s))
            (x0, y0), (x1, y1) = seq[i], seq[i + 1]
            self.d.line((x0, y0, x1, y1), fill=fill, width=max(1, int(ww)))
            r = ww / 2
            self.d.ellipse((x1 - r, y1 - r, x1 + r, y1 + r), fill=fill)
        if not closed and n:
            r = w * self.f * 0.22
            self.d.ellipse((p[0][0] - r, p[0][1] - r, p[0][0] + r, p[0][1] + r), fill=fill)

    def _shape(self, pts, fill, w, shade=None):
        pts = self._wob(pts)
        if fill is not None:
            self.d.polygon(self.pts(pts), fill=fill)
            if shade and self.mode == "classic":
                shade()
        if w and (self.mode == "classic" or fill is None):
            self._ink(pts, w, True)

    def _split(self, kind, x0, y0, x1, y1, fill, r=0):
        """Flat-vector split-tone: the right half of a big shape one shade darker. Never on faces/skin (a half-dark
        face reads as a bruise, not depth) - owner review 2026-12-12."""
        if fill is None or (x1 - x0) < 60 or (y1 - y0) < 60:
            return
        rr, gg, bb = fill[:3]
        if rr >= 200 and rr > gg > bb and 35 <= rr - bb <= 140:      # skin-like / face-disk colours
            return
        dark = _shade(fill, 0.86)
        if kind == "ell":
            self.d.chord(self.P(x0, y0, x1, y1), -90, 90, fill=dark)
        else:
            cx = (x0 + x1) / 2
            self.d.rounded_rectangle(self.P(cx, y0, x1, y1), radius=r * self.f, fill=dark)
            self.d.rectangle(self.P(cx, y0, min(x1, cx + r), y1), fill=dark)

    # -- primitives
    def ell(self, box, fill, w=6):
        x0, y0, x1, y1 = box
        if x1 < x0:
            x0, x1 = x1, x0
        if y1 < y0:
            y0, y1 = y1, y0
        if self.rot and (self.mode == "flat" or self.boil is None):
            pts = _ellipse_pts(x0, y0, x1, y1, 40)
            if fill is not None:
                self.d.polygon(self.pts(pts), fill=fill)
            if w and (fill is None or self.mode != "flat"):
                self._ink(pts, w, True)
            return
        if self.mode == "flat":
            if fill is None:
                self.d.ellipse(self.P(x0, y0, x1, y1), outline=INK, width=max(1, int(w * self.f)))
                return
            self.d.ellipse(self.P(x0, y0, x1, y1), fill=fill)
            if w:
                self._split("ell", x0, y0, x1, y1, fill)
            return
        if self.boil is None:
            self.d.ellipse(self.P(x0, y0, x1, y1), fill=fill, outline=INK if w else None,
                           width=max(1, int(w * self.f)))
            return
        rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
        big = STYLE["shade"] and fill is not None and rx > 30 and ry > 30 and w

        def shade():                                      # cel shadow crescent (lower right) + small highlight
            outer = _ellipse_pts(x0, y0, x1, y1, 22, -35, 125)
            cx, cy = (x0 + x1) / 2 - rx * 0.16, (y0 + y1) / 2 - ry * 0.16
            inner = _ellipse_pts(cx - rx * 0.9, cy - ry * 0.9, cx + rx * 0.9, cy + ry * 0.9, 22, -35, 125)[::-1]
            self.d.polygon(self.pts(outer + inner), fill=_shade(fill, 0.84))
            hl = _ellipse_pts(x0 + rx * 0.35, y0 + ry * 0.22, x0 + rx * 0.95, y0 + ry * 0.75, 10, 200, 250)
            self.d.line(self.pts(hl), fill=_shade(fill, 1.13), width=max(1, int(min(rx, ry) * 0.09 * self.f)))
        n = 44 if max(rx, ry) > 25 else 22
        self._shape(_ellipse_pts(x0, y0, x1, y1, n), fill, w, shade if big else None)

    def rect(self, box, fill, r=20, w=6):
        x0, y0, x1, y1 = box
        if x1 < x0:
            x0, x1 = x1, x0
        if y1 < y0:
            y0, y1 = y1, y0
        if self.rot and (self.mode == "flat" or self.boil is None):
            pts = _subdiv(_rrect_pts(x0, y0, x1, y1, r), True, 60)
            if fill is not None:
                self.d.polygon(self.pts(pts), fill=fill)
            if w and self.mode != "flat":
                self._ink(pts, w, True)
            return
        if self.mode == "flat":
            self.d.rounded_rectangle(self.P(x0, y0, x1, y1), radius=r * self.f, fill=fill)
            if w:
                self._split("rect", x0, y0, x1, y1, fill, r)
            return
        if self.boil is None:
            self.d.rounded_rectangle(self.P(x0, y0, x1, y1), radius=r * self.f, fill=fill,
                                     outline=INK if w else None, width=max(1, int(w * self.f)))
            return
        big = STYLE["shade"] and fill is not None and (x1 - x0) > 60 and (y1 - y0) > 60 and w

        def shade():                                      # darker band on the side away from the light
            bx = x1 - (x1 - x0) * 0.24
            band = _rrect_pts(bx, y0 + r * 0.4, x1 - 2, y1 - 2, max(0, r - 4))
            self.d.polygon(self.pts(band), fill=_shade(fill, 0.86))
        self._shape(_subdiv(_rrect_pts(x0, y0, x1, y1, r), True), fill, w, shade if big else None)

    def poly(self, pts, fill, w=6):
        if self.mode == "flat" or self.boil is None:
            p = self.pts(pts)
            self.d.polygon(p, fill=fill)
            if w and self.mode != "flat":
                self.d.line(p + [p[0]], fill=INK, width=max(1, int(w * self.f)), joint="curve")
            return
        self._shape(_subdiv(list(pts), True), fill, w)

    def line(self, pts, w=5, fill=OL):
        pts = list(pts)
        if self.boil is not None:
            pts = self._wob(_subdiv(pts, False))
        self._ink(pts, w, False, INK if fill == OL else fill)

    def stroke(self, pts, w, fill):
        """Thick coloured limb/tail. Classic: an ink outline that follows the SAME boiled path. Flat / cut-out:
        just the coloured strip (no outlines in those styles)."""
        pts = list(pts)
        if self.boil is not None:
            pts = self._wob(_subdiv(pts, False))
        if self.mode == "classic":
            self._ink(pts, w + 7, False, INK)
        self._ink(pts, w, False, fill)

    def chord(self, box, a0, a1, fill, w=3):
        if self.rot and (self.mode == "flat" or self.boil is None):
            x0, y0, x1, y1 = box
            if a1 < a0:
                a1 += 360
            pts = _ellipse_pts(x0, y0, x1, y1, 24, a0, a1)
            self.d.polygon(self.pts(pts), fill=fill)
            if w and self.mode != "flat":
                self._ink(pts, w, True)
            return
        if self.mode == "flat" or self.boil is None:
            self.d.chord(self.P(*box), a0, a1, fill=fill,
                         outline=INK if (w and self.mode != "flat") else None, width=max(1, int(w * self.f)))
            return
        x0, y0, x1, y1 = box
        if a1 < a0:
            a1 += 360
        arc = _ellipse_pts(x0, y0, x1, y1, 24, a0, a1)
        self._shape(arc, fill, w)

    def text(self, xy, s, size, fill, stroke=6, anchor="mm", font=TITLE_FONT):
        fnt = ImageFont.truetype(font, int(size * self.f))
        self.d.text(self.P(*xy), s, font=fnt, fill=fill, anchor=anchor, stroke_width=int(stroke * self.f),
                    stroke_fill=OL)


def star(pen, cx, cy, r, fill=(255, 220, 60)):
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    pen.poly(pts, fill, w=3)


# ------------------------------------------------------------------ expressions
NEUTRAL = dict(bl=0.0, br=0.0, til=0.0, tir=0.0, lid_l=0.12, lid_r=0.12, smile=0.15, smirk=0.0, eye=1.0,
               lx=0.0, ly=0.0, jaw=0.0)


class Track:
    """Expression keyframes [(t, {partial expr})] blended smoothly (default 0.3 s) - never snaps."""

    def __init__(self, keys, blend=0.3):
        self.blend = blend
        self.times, self.states = [], []
        cur = dict(NEUTRAL)
        for t, part in sorted(keys, key=lambda k: k[0]):
            cur = dict(cur, **part)
            self.times.append(t)
            self.states.append(dict(cur))

    def at(self, t):
        i = max([j for j, tt in enumerate(self.times) if tt <= t], default=0)
        prev = self.states[i - 1] if i > 0 else self.states[0]
        k = smooth((t - self.times[i]) / self.blend)
        return {key: lerp(prev[key], self.states[i][key], k) for key in NEUTRAL}


class Blinker:
    """Irregular, human blinking: every 2-5 s, sometimes a double blink, ~0.16 s each."""

    def __init__(self, seed, total):
        rnd = random.Random(seed)
        self.times, t = [], rnd.uniform(0.6, 2.0)
        while t < total:
            self.times.append(t)
            if rnd.random() < 0.2:
                self.times.append(t + 0.28)
            t += rnd.uniform(2.0, 5.0)

    def amount(self, t):
        for b in self.times:
            if b <= t < b + 0.16:
                return 1 - abs((t - b) / 0.08 - 1)          # 0 -> 1 -> 0 triangle
        return 0.0


def saccade(t, seed, amp=2.5):
    """Tiny eye darts (real eyes never sit dead still)."""
    k = int(t * 1.3 + seed * 7)
    rnd = random.Random(k * 7919 + seed)
    return rnd.uniform(-amp, amp), rnd.uniform(-amp * 0.6, amp * 0.6)


def draw_eye(pen, ex, ey, r, lid, lx, ly, skin, iris=None, spiral_t=None, happy=False):
    if lid >= 0.85:                                         # shut: a happy arch, or a relaxed downward curve
        bow = -0.55 if happy else 0.3
        pen.line([(ex + k * r * 1.05, ey + r * 0.15 + bow * r * (1 - k * k)) for k in np.linspace(-1, 1, 9)],
                 w=5)
        return
    pen.ell((ex - r, ey - r * 1.1, ex + r, ey + r * 1.1), (255, 255, 255), w=4)
    if spiral_t is not None:                               # dizzy spiral
        pts = [(ex + math.cos(a + spiral_t * 9) * a * r / 14, ey + math.sin(a + spiral_t * 9) * a * r / 14)
               for a in np.linspace(0.3, 12, 40)]
        pen.line(pts, w=3)
    else:
        if iris:
            ir = r * 0.62
            pen.ell((ex + lx - ir, ey + ly - ir, ex + lx + ir, ey + ly + ir), iris, w=0)
        pr = r * 0.4
        pen.ell((ex + lx - pr, ey + ly - pr, ex + lx + pr, ey + ly + pr), OL, w=0)
        pen.ell((ex + lx - pr * 0.25 + pr * 0.5, ey + ly - pr * 0.75, ex + lx + pr * 0.35 + pr * 0.5,
                 ey + ly - pr * 0.05), (255, 255, 255), w=0)                     # catch-light
    if lid > 0.02:                                          # upper lid as a skin-coloured chord of the eye
        s = 1 - 2 * lid
        a = math.degrees(math.asin(clamp(s, -1, 1)))
        pen.chord((ex - r, ey - r * 1.1, ex + r, ey + r * 1.1), 180 + a, 360 - a, skin, w=4)
        if lid > 0.08:                                      # the lid's edge (flat style has no outlines)
            yl = ey - r * 1.1 * s
            half = r * math.sqrt(max(0.0, 1 - s * s))
            pen.line([(ex - half, yl), (ex + half, yl)], w=4)


def draw_face(pen, cx, cy, s, e, talk, skin, blink=0.0, iris=None, gap=35, brows=True, mouth_dy=78,
              mouth_w=1.0, spiral_t=None, beak=False, brow_fill=OL, brow_w=6):
    r = 20 * s * e["eye"]
    for side, lidk, tilk, bk in ((-1, "lid_l", "til", "bl"), (1, "lid_r", "tir", "br")):
        ex = cx + side * gap * s
        lid = max(e[lidk], blink)
        draw_eye(pen, ex, cy, r, lid, e["lx"] * s, e["ly"] * s, skin, iris, spiral_t, happy=e["smile"] > 0.45)
        if brows:
            by = cy - 36 * s + e[bk] * s
            outer, inner = ex + side * 22 * s, ex - side * 20 * s
            if brow_fill != OL:                             # light brows get a dark outline to read clearly
                pen.line([(outer, by + 3 * s), (inner, by - e[tilk] * 9 * s)], w=brow_w + 4)
            pen.line([(outer, by + 3 * s), (inner, by - e[tilk] * 9 * s)], w=brow_w, fill=brow_fill)
    if beak:
        return
    my = cy + mouth_dy * s
    w = 22 * s * mouth_w
    lvl, shape = talk
    if lvl > 0:
        if shape == "O":
            rx, ry = 10 * s * mouth_w, (9 + 6 * lvl) * s
        else:
            rx, ry = (12 + 4 * lvl) * s * mouth_w, (4 + 5 * lvl) * s
        pen.ell((cx - rx, my - ry, cx + rx, my + ry), (150, 40, 50), w=4)
        if lvl >= 2:
            pen.ell((cx - rx * 0.5, my + ry * 0.2, cx + rx * 0.5, my + ry * 0.85), (230, 110, 120), w=0)
    elif e["jaw"] > 0.05:                                    # open mouth without speech (yawn, gasp, grin)
        ry = 22 * s * e["jaw"]
        pen.ell((cx - w * 0.8, my - ry * 0.4, cx + w * 0.8, my + ry), (150, 40, 50), w=4)
    else:                                                   # smile/frown/smirk curve
        pts = []
        for k in np.linspace(-1, 1, 9):
            y = my + e["smile"] * 12 * s * (1 - k * k) - e["smirk"] * 9 * s * k - e["smile"] * 2 * s
            pts.append((cx + k * w, y))
        pen.line(pts, w=6)


# ------------------------------------------------------------------ voices + lip-sync
class Voices:
    def __init__(self):
        from kokoro_onnx import Kokoro
        self.k = Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin")

    def say(self, text, voice, speed=1.0, pitch=1.0):
        a, _ = self.k.create(text, voice=voice, speed=speed, lang="en-us")
        a = a.astype(np.float32)
        if abs(pitch - 1.0) > 1e-3:
            a = shift_pitch(a, pitch)
        return a


def shift_pitch(a, factor):
    tmp = Path(__file__).parent / "out"
    tmp.mkdir(exist_ok=True)
    src, dst = tmp / "_p_in.wav", tmp / "_p_out.wav"
    sf.write(src, a, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af",
                    f"asetrate={int(SR * factor)},aresample={SR},atempo={1 / factor:.4f}", str(dst)], check=True)
    return sf.read(dst, dtype="float32")[0]


class Line:
    def __init__(self, who, text, start, audio):
        self.who, self.text, self.start, self.audio = who, text, start, audio
        self.end = start + len(audio) / SR
        hop = SR // FPS
        env = []
        for i in range(0, len(audio), hop):
            seg = audio[i:i + hop]
            env.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
        env = np.array(env)
        peak = max(1e-6, np.percentile(env, 95))
        sm, out, z = 0.0, [], []
        for i, v in enumerate(env / peak):                  # fast attack, slower release = no flicker
            sm = v if v > sm else sm * 0.55 + v * 0.45
            out.append(sm)
            seg = audio[i * hop:(i + 1) * hop]
            z.append(float(np.mean(np.abs(np.diff(np.sign(seg))))) if len(seg) > 2 else 0.0)
        self.env, self.zcr = out, z

    def mouth(self, t):
        if not (self.start <= t < self.end):
            return None
        i = min(len(self.env) - 1, int((t - self.start) * FPS))
        v = self.env[i]
        lvl = 0 if v < 0.18 else 1 if v < 0.45 else 2 if v < 0.75 else 3
        return lvl, ("O" if self.zcr[i] < 0.05 and lvl >= 2 else "A")


class Script:
    def __init__(self):
        self.lines = []

    def add(self, who, text, start, audio):
        ln = Line(who, text, start, audio)
        self.lines.append(ln)
        return ln

    def talk(self, who, t):
        for ln in self.lines:
            if ln.who == who:
                m = ln.mouth(t)
                if m:
                    return m
        return 0, "A"

    def speaking(self, who, t):
        return any(ln.who == who and ln.start <= t < ln.end for ln in self.lines)

    def _windows(self):
        """One caption at a time: each line shows from its start until a short tail OR the next line starts."""
        ls = sorted(self.lines, key=lambda l: l.start)
        out = []
        for i, ln in enumerate(ls):
            nxt = ls[i + 1].start if i + 1 < len(ls) else 1e9
            out.append((ln.start, min(ln.end + 0.25, nxt - 0.05), ln.text))
        return out

    def subtitle(self, t):
        for a, b, text in self._windows():
            if a - 0.04 <= t < b:
                return text
        return None

    def write_srt(self, path):
        """For YouTube's caption track. Kept in a separate folder: a .srt with the same name as the video makes
        players (VLC...) show it ON TOP of the burned-in subtitles = doubled captions."""
        def ts(x):
            h, m = int(x // 3600), int(x % 3600 // 60)
            return f"{h:02d}:{m:02d}:{x % 60:06.3f}".replace(".", ",")
        out = []
        for i, (a, b, text) in enumerate(self._windows(), 1):
            out += [str(i), f"{ts(a)} --> {ts(b)}", text, ""]
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text("\n".join(out), encoding="utf-8")


def draw_subtitle(img, text):
    """Readable captions on the OUTPUT frame (unaffected by camera moves): white on a soft dark box."""
    d = ImageDraw.Draw(img, "RGBA")
    fnt = ImageFont.truetype(SUB_FONT, 30)
    words, rows, row = text.split(), [], ""
    for w in words:
        test = (row + " " + w).strip()
        if d.textlength(test, font=fnt) > 900 and row:
            rows.append(row)
            row = w
        else:
            row = test
    rows.append(row)
    lh = 40
    total_h = lh * len(rows)
    y0 = OUT_H - 38 - total_h
    wmax = max(d.textlength(r, font=fnt) for r in rows)
    d.rounded_rectangle(((OUT_W - wmax) / 2 - 18, y0 - 10, (OUT_W + wmax) / 2 + 18, y0 + total_h + 6), radius=12,
                        fill=(0, 0, 0, 150))
    for i, r in enumerate(rows):
        d.text((OUT_W / 2, y0 + i * lh + lh / 2 - 2), r, font=fnt, fill=(255, 255, 255), anchor="mm",
               stroke_width=2, stroke_fill=(0, 0, 0))


def camera(img, zoom=1.0, cx=800, cy=450, dx=0.0, dy=0.0):
    if zoom > 1.001 or abs(dx) > 0.01 or abs(dy) > 0.01:
        cw, ch = RW / zoom, RH / zoom
        x0 = min(max(cx * F - cw / 2 + dx * F, 0), RW - cw)
        y0 = min(max(cy * F - ch / 2 + dy * F, 0), RH - ch)
        img = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    return img.convert("RGB").resize((OUT_W, OUT_H), Image.LANCZOS)


def _cam_crop(img, zoom, cx, cy, dx, dy):
    if zoom > 1.001 or abs(dx) > 0.01 or abs(dy) > 0.01:
        cw, ch = RW / zoom, RH / zoom
        x0 = min(max(cx * F - cw / 2 + dx * F, 0), RW - cw)
        y0 = min(max(cy * F - ch / 2 + dy * F, 0), RH - ch)
        img = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    return img.resize((OUT_W, OUT_H), Image.LANCZOS)


def camera_layers(far, near, zoom=1.0, cx=800, cy=450, dx=0.0, dy=0.0, parallax=0.55):
    """Two-plane camera: the far layer (sky, distant buildings) moves only `parallax` as much as the near layer
    (ground, props, characters) - cheap depth that makes a flat world feel like a place."""
    a = _cam_crop(far.convert("RGB"), zoom, 800 + (cx - 800) * parallax, cy, dx * parallax, dy * parallax)
    b = _cam_crop(near, zoom, cx, cy, dx, dy)
    a = a.convert("RGBA")
    a.alpha_composite(b)
    return a.convert("RGB")


def burst(pen, cx, cy, r, k, fill=(255, 214, 64), core=(255, 250, 230)):
    """Flat-cartoon IMPACT burst: jagged star that pops in and shrinks away (k = 0..1 through its life)."""
    if k <= 0 or k >= 1:
        return
    s = math.sin(math.pi * min(1.0, k * 1.6)) * r
    pts = []
    for i in range(16):
        rr = s * (1.0 if i % 2 == 0 else 0.55)
        a = i * math.pi / 8 + 0.3
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    pen.poly(pts, fill, w=0)
    pen.ell((cx - s * 0.35, cy - s * 0.35, cx + s * 0.35, cy + s * 0.35), core, w=0)


def speed_lines(pen, x, y, n=3, length=40, gap=16, vertical=True, fill=(255, 255, 255)):
    """Motion lines trailing a fast-moving thing."""
    for i in range(n):
        o = (i - (n - 1) / 2) * gap
        if vertical:
            pen.line([(x + o, y), (x + o, y + length * (0.7 + 0.3 * (i % 2)))], w=5, fill=fill)
        else:
            pen.line([(x, y + o), (x - length * (0.7 + 0.3 * (i % 2)), y + o)], w=5, fill=fill)


def title_card(img, title, sub, k):
    """End card drawn on the OUTPUT frame (unaffected by camera zoom). k = 0..1 fade-in progress."""
    d = ImageDraw.Draw(img)
    big = ImageFont.truetype(TITLE_FONT, 96)
    small = ImageFont.truetype(TITLE_FONT, 38)
    y = 120 - 30 * (1 - smooth(k))
    d.text((OUT_W / 2, y), title, font=big, fill=(255, 225, 40), anchor="mm", stroke_width=7, stroke_fill=OL)
    if sub:
        d.text((OUT_W / 2, y + 80), sub, font=small, fill=(255, 255, 255), anchor="mm", stroke_width=5,
               stroke_fill=OL)


# ------------------------------------------------------------------ classic-cartoon finishing
def paint_background(img, seed=1):
    """Gouache look, done ONCE per scene: edges wobble (smooth displacement), paper texture, slight softening."""
    from PIL import ImageFilter
    mode = STYLE.get("mode", "classic")
    if mode == "flat":                                   # flat vector: clean colour, no texture at all
        return img.convert("RGBA")
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    h, w = a.shape[:2]
    rng = np.random.default_rng(seed)

    def field(amp):
        small = rng.random((max(2, h // 70), max(2, w // 70))).astype(np.float32)
        im = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        return (np.asarray(im).astype(np.float32) / 255 - 0.5) * 2 * amp

    amp = 2.2 if mode == "classic" else 0.0            # cut-out: paper edges already torn, no extra wobble
    dx, dy = field(amp * F), field(amp * F)       # gentle: straight things (poles, frames) must still read straight
    yy, xx = np.mgrid[0:h, 0:w]
    a = a[np.clip((yy + dy).astype(np.int32), 0, h - 1), np.clip((xx + dx).astype(np.int32), 0, w - 1)]
    g = Image.fromarray((rng.random((h // 2, w // 2)) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
    g = np.asarray(g.filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32) / 255
    tex = 0.1 if mode == "classic" else 0.22             # construction paper shows its fibres
    a *= (1 - tex / 2 + tex * g)[..., None]
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur((0.5 if mode == "classic" else 0.3) * F))
    return out.convert("RGBA")


def new_layer():
    return Image.new("RGBA", (RW, RH), (0, 0, 0, 0))


def cel_composite(bg, layer, off=(9, 11), alpha=0.26):
    """Characters over the background. classic: offset drop shadow of a cel on glass; cutout: softer, deeper
    shadow of paper lifted off the page; flat: no shadow (clean vector)."""
    mode = STYLE.get("mode", "classic")
    if mode == "flat":
        out = bg.copy()
        out.alpha_composite(layer)
        return out
    if mode == "cutout":
        off, alpha = (6, 9), 0.42
    sh = Image.new("RGBA", layer.size, (16, 13, 20, 0))
    sh.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    if mode == "cutout":
        from PIL import ImageFilter
        sh = sh.filter(ImageFilter.GaussianBlur(2.5 * F))
    out = bg.copy()
    out.alpha_composite(sh, dest=(int(off[0] * F), int(off[1] * F)))
    out.alpha_composite(layer)
    return out


_GRAIN = []


def film_finish(out, n):
    """Very light animated paper grain + a few dust specks per drawing (on the small output frame: cheap)."""
    mode = STYLE.get("mode", "classic")
    if mode == "flat":
        return out
    if not _GRAIN:
        rng = np.random.default_rng(7)
        for _ in range(4):
            lum = (rng.normal(0.5, 0.2, (OUT_H, OUT_W)).clip(0, 1) * 255).astype(np.uint8)
            _GRAIN.append(Image.fromarray(np.dstack([lum, lum, lum, np.full_like(lum, 13)]), "RGBA"))
    base = out.convert("RGBA")
    base.alpha_composite(_GRAIN[n % 4])
    if mode == "cutout":                                 # paper: a second grain pass, no film dust
        base.alpha_composite(_GRAIN[(n + 2) % 4])
        return base.convert("RGB")
    d = ImageDraw.Draw(base)
    rnd = random.Random(n * 101 + 3)
    for _ in range(4):
        x, y, r = rnd.uniform(0, OUT_W), rnd.uniform(0, OUT_H), rnd.uniform(0.8, 2.0)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(59, 42, 28, 72))
    return base.convert("RGB")


# ------------------------------------------------------------------ render + audio
def render(frame_fn, total, path, twos=True, frames=None, progress=None):
    """Classic cartoons are animated ON TWOS: one new drawing every 2 frames (12 per second), each with the next
    line-boil variant. The second frame of each pair is an exact copy (also halves render time).
    frames=(a, b): render only frames a..b-1 (one slice of a parallel render; a should be a multiple of the hold)."""
    global _SEED
    n = int(total * FPS)
    a, b = frames if frames else (0, n)
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                             f"{OUT_W}x{OUT_H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                             "-crf", "18", "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)
    mode = STYLE.get("mode", "classic")
    hold = ({"classic": 2, "flat": 1, "cutout": 3}[mode]) if twos else 1   # on twos / on ones / on threes
    last = None
    for i in range(a, b):
        if i % hold and last is not None:
            proc.stdin.write(last)
            continue
        drawing = i // hold
        _SEED = None if mode == "flat" else drawing % (5 if mode == "cutout" else 4)
        img = frame_fn(i, (i - i % hold) / FPS)
        if STYLE["boil"]:
            img = film_finish(img, drawing)
        last = img.tobytes()
        proc.stdin.write(last)
        if progress and (i - a) % 240 == 0:
            progress(i - a, b - a)
    _SEED = None
    proc.stdin.close()
    proc.wait()
    if proc.returncode:
        raise RuntimeError(f"ffmpeg failed writing {path}")


def load_audio(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(MSR), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


class Mixer:
    def __init__(self, total):
        self.total = total
        self.mix = np.zeros(int(total * MSR) + MSR, np.float32)
        self.voice = np.zeros_like(self.mix)

    def add(self, sig, at, gain=1.0):
        i = int(at * MSR)
        if i >= len(self.mix):
            return
        j = min(len(self.mix), i + len(sig))
        self.mix[i:j] += sig[: j - i] * gain

    def sfx(self, name, at, gain=0.6):
        self.add(load_audio(LIB / "sfx" / name), at, gain)

    def line(self, ln, gain=1.0):
        a = ln.audio
        up = np.interp(np.arange(int(len(a) * MSR / SR)) * SR / MSR, np.arange(len(a)), a).astype(np.float32)
        self.add(up, ln.start, gain)
        self.voice[int(ln.start * MSR): int(ln.end * MSR)] = 1

    def music(self, name, gain=0.16, duck=0.55, silence=()):
        m = load_audio(LIB / "music" / name)
        bed = np.resize(m, len(self.mix)) * gain
        dk = np.convolve(self.voice, np.ones(4800) / 4800, mode="same")
        bed *= 1 - duck * np.clip(dk, 0, 1)
        for a, b in silence:                                 # comedic beat: music drops out
            i, j = int(a * MSR), int(b * MSR)
            bed[i:j] *= np.linspace(1, 0, j - i) ** 0 * 0.05
        fade = np.ones_like(bed)
        n = int(1.5 * MSR)
        fade[int(self.total * MSR) - n:int(self.total * MSR)] = np.linspace(1, 0, n)
        fade[int(self.total * MSR):] = 0
        self.mix += bed * fade

    def finish(self, video, out_path):
        mix = self.mix[: int(self.total * MSR)]
        mix = mix / (max(1e-6, np.abs(mix).max()) / 0.9)
        wav = Path(video).with_suffix(".wav")
        sf.write(wav, mix, MSR)
        tmp = Path(video).with_name("pass1.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(wav), "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                        str(tmp)], check=True)
        err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp), "-af", "ebur128", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        m = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
        gain = -14 - float(m[-1]) if m else 0.0
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-c:v", "copy", "-af",
                        f"volume={gain:.2f}dB,alimiter=limit=0.79:level=0", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", str(out_path)], check=True)
        tmp.unlink(missing_ok=True)
        wav.unlink(missing_ok=True)
        return gain
