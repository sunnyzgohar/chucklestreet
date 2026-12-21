"""Director: write an episode as timed actions, get a finished video + comedy score.

    ep = Episode("THE ICY STEP")
    bowly = ep.actor("bowly", rigs.draw_bowly, rigs.BOWLY_DEFAULT, x=260)
    bowly.walk(600).face(lx=4, smile=0.4).pose(0.4, legs="splits", splay=1.0)...
    ep.shot(0, "follow", actor=bowly)          # camera tracks him (cuts and eased moves: see Episode.shot)
    ep.main(make_scene, "S01E01_The_Icy_Step")  # command line: full parallel render / stills / one slice

Actions are chained per actor; each starts where the previous ended (or at=t). Numeric fields tween with easing,
everything else switches at the start of the action. Walking records footsteps, which the score turns into
"mickey-mousing" bass notes. Faces are keyframes blended smoothly (toon.Track).
"""
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

import comedy_sfx as C
import toon as T
from toon import Blinker, Pen, Track

STEP = math.pi / 12                       # one foot plant every 0.262 s at walk phase rate 12 rad/s


def ease(k, kind="inout"):
    k = max(0.0, min(1.0, k))
    if kind == "in":
        return k * k
    if kind == "out":
        return 1 - (1 - k) ** 2
    if kind == "linear":
        return k
    if kind == "back":                    # overshoot then settle (cartoon snap)
        c1 = 1.70158
        return 1 + (c1 + 1) * (k - 1) ** 3 + c1 * (k - 1) ** 2
    return k * k * (3 - 2 * k)


def contact_sheets(frames, out_dir, cols=3, rows=3, w=640):
    """[(t, image)] -> sheet_01.png, sheet_02.png ...: frames side by side, each with its time written above it."""
    from PIL import Image, ImageDraw, ImageFont
    h, per = w * 9 // 16, cols * rows
    font = ImageFont.load_default(size=22)
    for s in range(0, len(frames), per):
        sheet = Image.new("RGB", (cols * w, rows * (h + 30)), (24, 24, 30))
        d = ImageDraw.Draw(sheet)
        for i, (t, img) in enumerate(frames[s:s + per]):
            x, y = (i % cols) * w, (i // cols) * (h + 30)
            sheet.paste(img.convert("RGB").resize((w, h), Image.LANCZOS), (x, y + 30))
            d.text((x + 8, y + 3), f"{t:.2f} s", fill=(255, 255, 255), font=font)
        sheet.save(Path(out_dir) / f"sheet_{s // per + 1:02d}.png")


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _tween(st0, extra, k):
    """Numeric fields move from their start value by k (0..1); others switch at once."""
    s = {}
    for kk, v in extra.items():
        s[kk] = st0[kk] + (v - st0[kk]) * k if _num(v) and _num(st0.get(kk)) else v
    return s


class Actor:
    def __init__(self, ep, name, draw, default, **init):
        self.ep, self.name, self.draw_fn = ep, name, draw
        self.st = dict(default, **init)
        self.st0 = dict(self.st)
        self.segs = []                    # (t0, t1, fn, start_state, end_state)
        self.t = 0.0
        self.faces = [(0.0, {})]
        self.blinker = Blinker(sum(map(ord, name)) % 97, 100000)
        self.steps = []                   # footstep times (score)

    # ---- timeline plumbing
    def _add(self, dur, fn, end, at=None):
        t0 = self.t if at is None else at
        st0 = dict(self.st)
        st1 = end(st0)
        self.segs.append((t0, t0 + dur, fn, st0, st1))
        self.st, self.t = st1, t0 + dur
        return self

    def at(self, t):
        """Move this actor's time cursor (never backwards into actions already scheduled: Episode.check)."""
        self.t = t
        return self

    def wait(self, dur):
        return self._add(dur, lambda st0, u, t: st0, lambda st0: dict(st0))

    def set(self, **kv):
        """Instant change (no tween)."""
        return self._add(0.0, lambda st0, u, t: dict(st0, **kv), lambda st0: dict(st0, **kv))

    def pose(self, dur, ease_kind="inout", at=None, **tg):
        def fn(st0, u, t):
            return dict(st0, **_tween(st0, tg, ease(u, ease_kind)))
        return self._add(dur, fn, lambda st0: dict(st0, **tg), at)

    def walk(self, to_x, speed=150.0, at=None, arms="swing", rate=12.0, ease_kind="linear", **extra):
        x0 = self.st["x"]
        dur = max(0.3, abs(to_x - x0) / speed)
        facing = 1 if to_x >= x0 else -1
        t0 = self.t if at is None else at
        k = 0
        while k * STEP * 12 / rate < dur:
            self.steps.append(t0 + k * STEP * 12 / rate)
            k += 1

        def fn(st0, u, t):
            return dict(st0, x=x0 + (to_x - x0) * ease(u, ease_kind), legs="walk", arms=arms, facing=facing,
                        phase=st0["phase"] + rate * u * dur, **extra)
        return self._add(dur, fn, lambda st0: dict(st0, x=to_x, legs="stand", arms="down", facing=facing,
                                                    phase=0.0, **extra), t0)

    def path(self, dur, pts, ease_kind="inout", at=None, **extra):
        """Move along a polyline of (x, y) points (flight, a thrown prop, a slide with a bump). Numeric extras
        (spin=720) tween along the way."""
        pts = [(self.st["x"], self.st["y"])] + list(pts)
        lens = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        tot = sum(lens) or 1.0

        def fn(st0, u, t):
            k_all = ease(u, ease_kind)
            d = k_all * tot
            for i, L in enumerate(lens):
                if d <= L or i == len(lens) - 1:
                    k = 0 if L == 0 else min(1.0, d / L)
                    x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k
                    y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k
                    return dict(st0, x=x, y=y, **_tween(st0, extra, k_all))
                d -= L
            return dict(st0, **extra)
        return self._add(dur, fn, lambda st0: dict(st0, x=pts[-1][0], y=pts[-1][1], **extra), at)

    def arc(self, dur, to_x, to_y, height=-120, at=None, ease_kind="linear", **extra):
        """Ballistic hop/flight: straight line plus a parabola (height < 0 = up). Numeric extras tween."""
        x0, y0 = self.st["x"], self.st["y"]

        def fn(st0, u, t):
            k = ease(u, ease_kind)
            return dict(st0, x=x0 + (to_x - x0) * k, y=y0 + (to_y - y0) * k + height * 4 * k * (1 - k),
                        **_tween(st0, extra, k))
        return self._add(dur, fn, lambda st0: dict(st0, x=to_x, y=to_y, **extra), at)

    def face(self, at=None, **expr):
        self.faces.append((self.t if at is None else at, expr))
        return self

    # ---- evaluation
    def state_at(self, t):
        cur = self.st0
        for t0, t1, fn, st0, st1 in self.segs:
            if t < t0:
                break
            if t < t1 and t1 > t0:
                return fn(st0, (t - t0) / (t1 - t0), t)
            cur = st1
        return cur

    def compile(self):
        self.track = Track(self.faces, blend=0.25)

    def draw(self, pen, t):
        s = self.state_at(t)
        face = self.track.at(t)
        self.draw_fn(pen, s, face, t, blink=self.blinker.amount(t))


class Episode:
    def __init__(self, title, series="MR. BOWLY", channel="CHUCKLE STREET"):
        self.title, self.series, self.channel = title, series, channel
        self.actors, self.props = [], []
        self.cues = []                    # (t, signal-or-library-name, gain)
        self.cam = [(0.0, 800.0, 450.0, 1.0, "linear")]
        self.shots = []                   # (t, kind, ease, params) - preferred over cam keys when present
        self.shakes = []                  # (t, amp, dur)
        self.music = []                   # ("funk"|"waltz"|"silence", t0, t1)
        self.length = 0.0
        self.step_notes = ["C3", "E3", "G3", "A3", "G3", "E3"]

    def actor(self, name, draw, default, is_prop=False, **init):
        """is_prop=True: drawn on the background plane under the characters (a newspaper on the ground).
        Everything else in **init is the actor's starting state (e.g. prop="mug" = what Bowly holds)."""
        a = Actor(self, name, draw, default, **init)
        (self.props if is_prop else self.actors).append(a)
        return a

    # ---- sound
    def cue(self, t, sound, gain=0.6):
        self.cues.append((t, sound, gain))

    def section(self, kind, t0, t1):
        if t1 - t0 > 0.05:
            self.music.append((kind, t0, t1))

    # ---- camera, old style: keyframes (kept for simple pieces)
    def camera(self, t, cx, cy=470.0, zoom=1.5, interp="smooth"):
        self.cam.append((t, cx, cy, zoom, interp))

    def follow(self, actor, t0, t1, dx=60.0, cy=470.0, zoom=1.5, lag=0.3, every=0.25, clamp=(560, 1040)):
        t = t0
        while t <= t1 + 1e-6:
            x = actor.state_at(max(0.0, t - lag))["x"] + dx
            self.cam.append((t, min(max(x, clamp[0]), clamp[1]), cy, zoom, "linear"))
            t += every

    def cam_at(self, t):
        keys = sorted(self.cam, key=lambda k: k[0])
        prev = keys[0]
        for k in keys:
            if k[0] > t:
                span = k[0] - prev[0]
                u = 0 if span <= 0 else (t - prev[0]) / span
                u = ease(u, "inout") if k[4] == "smooth" else u
                return tuple(prev[i] + (k[i] - prev[i]) * u for i in (1, 2, 3))
            prev = k
        return prev[1], prev[2], prev[3]

    # ---- camera, shot list: each shot runs until the next one starts
    def shot(self, t, kind="hold", cut=False, ease=0.6, **kw):
        """kind  hold   : cx, cy, zoom - a fixed framing
                 follow : actor, dx, cy, zoom, lag - tracks the actor (smoothed over 0.6 s)
                 on     : actor, dx, dy, zoom - holds on where the actor is when the shot starts (reaction shot)
                 move   : cx, cy, zoom, to=(cx, cy, zoom), dur - a planned pan/zoom
        cut=True is a hard cut; otherwise the camera eases over from the previous shot in `ease` seconds."""
        self.shots.append((t, kind, 0.0 if cut else ease, kw))

    def _view(self, i, t):
        t0, kind, _, kw = self.shots[i]
        z = kw.get("zoom", 1.5)
        if kind == "hold":
            return kw.get("cx", 800.0), kw.get("cy", 470.0), z
        if kind == "follow":
            a, lag = kw["actor"], kw.get("lag", 0.2)
            xs = [a.state_at(max(0.0, t - lag - k * 0.1))["x"] for k in range(7)]
            return sum(xs) / len(xs) + kw.get("dx", 0.0), kw.get("cy", 470.0), z
        if kind == "on":
            s = kw["actor"].state_at(t0)
            return s["x"] + kw.get("dx", 0.0), s["y"] + kw.get("dy", -60.0), z
        if kind == "move":
            k = ease((t - t0) / kw["dur"], "inout")
            cx1, cy1, z1 = kw["to"]
            cx0, cy0 = kw.get("cx", 800.0), kw.get("cy", 470.0)
            return cx0 + (cx1 - cx0) * k, cy0 + (cy1 - cy0) * k, z + (z1 - z) * k
        raise ValueError(f"unknown shot kind {kind}")

    def shot_at(self, t):
        i = 0
        for j, s in enumerate(self.shots):
            if s[0] <= t:
                i = j
        view = self._view(i, t)
        t0, _, e, _ = self.shots[i]
        if i > 0 and e > 0 and t < t0 + e:
            prev = self._view(i - 1, t)
            k = ease((t - t0) / e, "inout")
            view = tuple(prev[n] + (view[n] - prev[n]) * k for n in range(3))
        return view

    def shake(self, t, amp=14.0, dur=0.45):
        self.shakes.append((t, amp, dur))

    def shake_at(self, t):
        dx = 0.0
        for t0, amp, dur in self.shakes:
            if t0 <= t < t0 + dur:
                dx += amp * math.exp(-(t - t0) * 9) * math.sin((t - t0) * 85)
        return dx

    # ---- checks
    def check(self):
        """Every actor's actions must run in time order (state_at relies on it). Returns a list of problems."""
        bad = []
        for a in self.actors + self.props:
            for (p0, p1, *_), (q0, q1, *_) in zip(a.segs, a.segs[1:]):
                if q0 < p1 - 1e-6:
                    bad.append(f"{a.name}: action at {q0:.2f}s starts before the previous one ends ({p1:.2f}s)")
        return bad

    # ---- render
    def prepare(self, length=None):
        self.length = length or max([a.t for a in self.actors + self.props] + [10.0]) + 1.0
        for a in self.actors + self.props:
            a.compile()
        self.shots.sort(key=lambda s: s[0])       # stable: of two shots at the same time, the later-added wins
        bad = self.check()
        if bad:
            raise ValueError("timeline problems:\n  " + "\n  ".join(bad[:20]))

    def frame(self, scene, t):
        if hasattr(scene, "set_time"):                # scenes with several locations switch their plates here
            scene.set_time(t)
        if hasattr(scene, "near_back"):           # a mid-ground (a bus on the road behind the fence) between 2 plates
            near = scene.near_back.copy()
            scene.draw_mid(Pen(near), t)
            near.alpha_composite(scene.near_front)
        else:
            near = scene.near.copy()
        pen = Pen(near)
        scene.draw_dynamic(pen, t)
        for a in self.props:
            a.draw(pen, t)
        layer = T.new_layer()
        lp = Pen(layer)
        for a in self.actors:
            a.draw(lp, t)
        if hasattr(scene, "draw_front"):          # things in FRONT of characters (snow banks, door frames)
            scene.draw_front(lp, t)
        near = T.cel_composite(near, layer)
        cx, cy, zoom = self.shot_at(t) if self.shots else self.cam_at(t)
        sh = self.shake_at(t)
        out = T.camera_layers(scene.far, near, zoom, cx, cy, sh, sh * 0.5)
        scene.overlay(out, t)
        return out

    def render(self, scene, video_path, out_path, length=None):
        """Single-process render + mix (small pieces). Episodes use main() for the parallel render."""
        self.prepare(length)
        T.render(lambda i, t: self.frame(scene, t), self.length, video_path)
        return self.mix(video_path, out_path)

    def main(self, make_scene, name, out_dir, length=None, workers=4):
        """Command line of an episode script:
             python ep.py                  render in `workers` parallel slices, join, score -> finished episode
             python ep.py --stills 9,42.5  PNG frames at those times (quick visual check, seconds each)
             python ep.py --part 2/4       (internal) render one slice of frames"""
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        self.prepare(length)
        args = sys.argv[1:]
        if args[:1] == ["--camera"]:                  # framing check: how zoomed-in is this episode?
            zs, t = [], 7.0
            while t < self.length - 5:
                zs.append(self.shot_at(t)[2])
                t += 0.25
            n = max(1, len(zs))
            print(f"avg zoom {sum(zs) / n:.2f} | wide (<=1.2) {100 * sum(z <= 1.2 for z in zs) / n:.0f}% | "
                  f"close (>=1.55) {100 * sum(z >= 1.55 for z in zs) / n:.0f}%  (E1 reference: 1.51 / 15% / 16%)")
            return
        if args[:1] == ["--stills"]:
            scene = make_scene()
            sd = out_dir / "stills"
            sd.mkdir(exist_ok=True)
            frames = []
            for ts in args[1].split(","):
                t = float(ts)
                img = self.frame(scene, t)
                img.save(sd / f"still_{t:07.2f}.png")
                frames.append((t, img))
            if "--sheet" in args:                     # + contact sheets (3 x 3, time-labelled) for a quick overview
                contact_sheets(frames, sd)
            print(f"stills written to {sd}", flush=True)
            return
        n = int(self.length * T.FPS)
        if args[:1] == ["--part"]:
            k, m = map(int, args[1].split("/"))
            a, b = n * k // m, n * (k + 1) // m
            scene = make_scene()
            t0 = time.time()

            def prog(done, total):
                el = time.time() - t0
                print(f"part {k}: {done}/{total} frames, {el / max(done, 1):.2f} s/frame", flush=True)
            T.render(lambda i, t: self.frame(scene, t), self.length, out_dir / f"_part{k}.mp4", frames=(a, b),
                     progress=prog)
            return
        print(f"{name}: {self.length:.1f} s ({self.length / 60:.2f} min), {n} frames, {workers} workers",
              flush=True)
        t0 = time.time()
        procs = [subprocess.Popen([sys.executable, sys.argv[0], "--part", f"{k}/{workers}"])
                 for k in range(workers)]
        codes = [p.wait() for p in procs]
        if any(codes):
            raise RuntimeError(f"a render slice failed: exit codes {codes}")
        lst = out_dir / "_parts.txt"
        lst.write_text("".join(f"file '_part{k}.mp4'\n" for k in range(workers)), encoding="utf-8")
        video = out_dir / f"_{name}_video.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                        str(video)], check=True)
        for k in range(workers):
            os.remove(out_dir / f"_part{k}.mp4")
        lst.unlink()
        g = self.mix(video, out_dir / f"{name}.mp4")
        video.unlink()
        print(f"done in {(time.time() - t0) / 60:.1f} min -> {out_dir / (name + '.mp4')} (loudness {g:+.1f} dB)",
              flush=True)

    def mix(self, video_path, out_path):
        L, SR = self.length, C.SR
        mx = T.Mixer(L)
        # music sections
        bed = np.zeros(int(L * SR), np.float32)
        for kind, t0, t1 in self.music:
            i, j = int(t0 * SR), min(len(bed), int(t1 * SR))
            if kind == "funk":
                seg = C.funky_bed(t1 - t0 + 0.1, bpm=60 / (2 * STEP))
            elif kind == "waltz":
                seg = C.waltz(t1 - t0 + 0.1)
            elif kind == "galop":
                seg = C.galop(t1 - t0 + 0.1)
            else:
                continue
            seg = seg[: j - i]
            n = min(len(seg), int(0.06 * SR))
            seg[:n] *= np.linspace(0, 1, n)
            seg[-n:] *= np.linspace(1, 0, n)
            bed[i:i + len(seg)] += seg
        mx.add(bed, 0, 0.42)
        # mickey-mousing footsteps
        for a in self.actors:
            for k, st in enumerate(sorted(a.steps)):
                if st < L:
                    mx.add(C.pizz(C.hz(self.step_notes[k % len(self.step_notes)]), 0.35), st, 0.45)
        for t, snd, g in self.cues:
            if isinstance(snd, str):
                mx.sfx(snd, t, g)
            else:
                mx.add(snd, t, g)
        return mx.finish(video_path, out_path)
